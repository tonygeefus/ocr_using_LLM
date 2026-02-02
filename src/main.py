"""
Main FastAPI application.
"""
import base64
import uuid
from datetime import datetime
from typing import List
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles

from config.settings import settings
from config.database import init_database
from src.core.auth import authenticate_user, create_access_token, verify_token
from src.models.schemas import (
    LoginRequest, LoginResponse, DocumentConfigResponse, 
    DocumentConfigFinalizeRequest, ProcessingResponse, HealthResponse,
    ProcessingAcknowledgment, ProcessingStatusResponse,
    EnhancedDocumentConfigRequest, EnhancedDocumentConfigResponse,
    EnhancedDocumentConfigFinalizeRequest, FieldExtractionResponse
)
from src.services.ai_processor import ai_processor
from src.services.document_service import document_service
from src.services.processing_service import processing_service

# Initialize FastAPI app
app = FastAPI(
    title="OCR Document Processing System",
    description="AI-powered document processing with SAP BTP integration",
    version="2.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    init_database()
    settings.validate_required_settings()


# Dependency to get current user from JWT token
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token."""
    token = credentials.credentials
    payload = verify_token(token)
    username = payload.get("sub")
    
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Get user details from database
    from src.core.auth import get_user_by_username
    user = get_user_by_username(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user


# Dependency for admin-only access
async def admin_only(user: dict = Depends(get_current_user)):
    """Ensure user has admin role."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


# Routes
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the main frontend page."""
    return FileResponse("templates/index.html")


@app.post("/api/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Authenticate user and return JWT token."""
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Create JWT token
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    
    return LoginResponse(
        username=user["username"],
        role=user["role"],
        access_token=access_token
    )


@app.get("/api/admin/documents")
async def get_documents(user: dict = Depends(get_current_user)):
    """Get all document configurations."""
    try:
        documents = document_service.get_document_configs(user["username"])
        
        # Transform documents to match response format
        transformed_documents = [{
            "documentId": doc['document_id'],
            "documentName": doc['document_name'],
            "webhook": doc['webhook'],
            "fields": doc['fields'],
            "createdBy": doc['created_by'],
            "createdAt": doc['created_at']
        } for doc in documents]
        
        return JSONResponse({
            "documents": transformed_documents
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving documents: {str(e)}")




@app.post("/api/process/{document_id}", response_model=ProcessingAcknowledgment)
async def process_document(
    document_id: str,
    document: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Process a document against a configured document type asynchronously."""
    try:
        # Verify document configuration exists
        config_entry = document_service.get_document_config(document_id)
        if not config_entry:
            raise HTTPException(
                status_code=404,
                detail=f"Document configuration not found for ID: {document_id}"
            )

        # Validate webhook configuration
        if not config_entry.get("webhook"):
            raise HTTPException(
                status_code=400,
                detail="Webhook URL is not configured for this document type"
            )

        # Read and validate file
        file_contents = await document.read()
        if not file_contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )
        
        # Simple file type validation
        if document.content_type not in ['image/jpeg', 'image/png', 'application/pdf']:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Please upload JPEG, PNG, or PDF"
            )

        # Generate processing ID
        processing_id = str(uuid.uuid4())

        # Create processing job in database
        job_created = processing_service.create_processing_job(
            processing_id=processing_id,
            document_id=document_id,
            user_id=user["username"],
            file_content=file_contents,
            file_type=document.content_type
        )

        if not job_created:
            raise HTTPException(
                status_code=500,
                detail="Failed to create processing job"
            )

        # Add background task for processing
        background_tasks.add_task(
            processing_service.process_document_async,
            processing_id=processing_id,
            document_id=document_id,
            file_content=file_contents,
            webhook_url=config_entry["webhook"]
        )

        # Return immediate acknowledgment
        return ProcessingAcknowledgment(
            processing_id=processing_id,
            document_id=document_id,
            document_name=config_entry["document_name"],
            timestamp=datetime.now().isoformat(),
            estimated_completion="30-60 seconds"
        )

    except HTTPException as he:
        raise
    except Exception as e:
        print(f"Unexpected error in process_document: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to initiate document processing"
        )


@app.get("/api/processing/{processing_id}/status", response_model=ProcessingStatusResponse)
async def get_processing_status(processing_id: str, user: dict = Depends(get_current_user)):
    """Get the status of a processing job."""
    try:
        status_data = processing_service.get_processing_status(processing_id)
        
        if not status_data:
            raise HTTPException(status_code=404, detail="Processing job not found")
        
        # Parse result_data if it exists
        result_data = None
        if status_data.get('result_data'):
            try:
                import json
                result_data = json.loads(status_data['result_data']) if isinstance(status_data['result_data'], str) else status_data['result_data']
            except (json.JSONDecodeError, TypeError):
                result_data = status_data['result_data']
        
        return ProcessingStatusResponse(
            processing_id=status_data['processing_id'],
            document_id=status_data['document_id'],
            user_id=status_data['user_id'],
            status=status_data['status'],
            created_at=status_data['created_at'],
            updated_at=status_data.get('updated_at'),
            result_data=result_data,
            error=status_data.get('error')
        )
    
    except HTTPException as he:
        raise
    except Exception as e:
        print(f"Error getting processing status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get processing status")


@app.delete("/api/admin/document/{document_id}")
async def delete_document(document_id: str, user: dict = Depends(admin_only)):
    """Delete a document configuration."""
    try:
        success = document_service.delete_document_config(document_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Document configuration not found")
        
        return JSONResponse({
            "message": "Document configuration deleted successfully",
            "documentId": document_id
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")


# Enhanced API endpoints for complex field configuration

@app.post("/api/admin/document/enhanced/configure", response_model=FieldExtractionResponse)
async def configure_enhanced_document(
    documentName: str = Form(...),
    webhook: str = Form(...),
    documentType: str = Form(None),
    documentSample: UploadFile = File(...),
    user: dict = Depends(admin_only)
):
    """Configure a new document type with enhanced field extraction."""
    try:
        # Read and encode document
        file_content = await documentSample.read()
        image_base64 = base64.b64encode(file_content).decode('utf-8')

        # Extract enhanced fields using AI with document type context
        extraction_result = ai_processor.extract_enhanced_fields_from_sample(image_base64, documentType)
        
        # Ensure fields are not empty
        if not extraction_result.get("fields"):
            from src.models.schemas import EnhancedDocumentField, FieldType, DataType
            extraction_result["fields"] = [
                EnhancedDocumentField(
                    human_name="Default Field",
                    json_key="default_field",
                    field_type=FieldType.SIMPLE,
                    data_type=DataType.STRING
                )
            ]

        # Save enhanced document configuration
        from src.services.json_structure_generator import json_structure_generator
        document_id = document_service.save_enhanced_document_config(
            user_id=user["username"],
            document_name=documentName,
            webhook=webhook,
            document_type=documentType or extraction_result.get("document_type", "unknown"),
            fields=extraction_result["fields"],
            sample_json_structure=extraction_result.get("sample_json_structure", {}),
            document_sample=file_content
        )

        return FieldExtractionResponse(
            document_id=document_id,
            document_name=documentName,
            detected_structure=extraction_result.get("structure_complexity", "simple"),
            fields=extraction_result["fields"],
            confidence_score=extraction_result.get("confidence_score", 0.8),
            sample_json_structure=extraction_result.get("sample_json_structure", {}),
            suggestions=extraction_result.get("suggestions", [])
        )

    except Exception as e:
        print(f"Enhanced Document Configuration Error: {e}")
        raise HTTPException(status_code=500, detail=f"Enhanced configuration failed: {str(e)}")


@app.post("/api/admin/document/enhanced/configuration/{document_id}/finalize")
async def finalize_enhanced_document_configuration(
    document_id: str,
    request: EnhancedDocumentConfigFinalizeRequest,
    user: dict = Depends(admin_only)
):
    """Finalize enhanced document configuration with complex field structures."""
    # Validate document exists
    existing_config = document_service.get_document_config(document_id)
    if not existing_config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    
    # Validate field structure
    from src.services.json_structure_generator import json_structure_generator
    validation_issues = json_structure_generator.validate_field_structure(request.fields)
    if validation_issues:
        raise HTTPException(
            status_code=400, 
            detail=f"Field validation failed: {'; '.join(validation_issues)}"
        )
    
    # Generate sample JSON structure
    sample_structure = json_structure_generator.generate_sample_structure(request.fields)
    
    # Update enhanced document configuration
    success = document_service.update_enhanced_document_fields(
        document_id, 
        request.fields, 
        sample_structure
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update enhanced configuration")
    
    return JSONResponse({
        "message": "Enhanced document configuration finalized",
        "documentId": document_id,
        "sampleJsonStructure": sample_structure
    })


@app.get("/api/admin/document/{document_id}/preview")
async def get_document_preview(document_id: str, user: dict = Depends(get_current_user)):
    """Get document configuration preview with sample JSON structure."""
    try:
        config = document_service.get_enhanced_document_config(document_id)
        if not config:
            raise HTTPException(status_code=404, detail="Document configuration not found")
        
        return JSONResponse({
            "documentId": document_id,
            "documentName": config["document_name"],
            "documentType": config.get("document_type", "unknown"),
            "fields": config["enhanced_fields"] if config.get("enhanced_fields") else config["fields"],
            "sampleJsonStructure": config.get("sample_json_structure", {}),
            "fieldStructureVersion": config.get("field_structure_version", "1.0")
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving document preview: {str(e)}")


@app.post("/api/admin/document/{document_id}/validate-structure")
async def validate_document_structure(
    document_id: str,
    fields: List[dict],
    user: dict = Depends(admin_only)
):
    """Validate field structure and return validation results."""
    try:
        from src.models.schemas import EnhancedDocumentField
        from src.services.json_structure_generator import json_structure_generator
        
        # Convert dict fields to EnhancedDocumentField objects
        enhanced_fields = []
        for field_data in fields:
            try:
                field = EnhancedDocumentField(**field_data)
                enhanced_fields.append(field)
            except Exception as e:
                return JSONResponse({
                    "valid": False,
                    "issues": [f"Invalid field data: {str(e)}"]
                })
        
        # Validate structure
        issues = json_structure_generator.validate_field_structure(enhanced_fields)
        
        # Generate sample structure if valid
        sample_structure = {}
        if not issues:
            sample_structure = json_structure_generator.generate_sample_structure(enhanced_fields)
        
        return JSONResponse({
            "valid": len(issues) == 0,
            "issues": issues,
            "sampleJsonStructure": sample_structure
        })
    
    except Exception as e:
        return JSONResponse({
            "valid": False,
            "issues": [f"Validation error: {str(e)}"]
        })


@app.get("/api/user/processing-history")
async def get_user_processing_history(user: dict = Depends(get_current_user)):
    """Get processing history for the current user."""
    try:
        from config.database import get_db_connection
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT pj.processing_id, pj.document_id, pj.status, pj.created_at, 
                       pj.updated_at, pj.result_data, pj.error, dc.document_name
                FROM processing_jobs pj
                LEFT JOIN document_configs dc ON pj.document_id = dc.document_id
                WHERE pj.user_id = ?
                ORDER BY pj.created_at DESC
            ''', (user["username"],))
            
            rows = cursor.fetchall()
            
            history = []
            for row in rows:
                row_dict = dict(row)
                
                # Parse result_data if it exists
                result_data = None
                if row_dict.get('result_data'):
                    try:
                        import json
                        result_data = json.loads(row_dict['result_data']) if isinstance(row_dict['result_data'], str) else row_dict['result_data']
                    except (json.JSONDecodeError, TypeError):
                        result_data = row_dict['result_data']
                
                history.append({
                    "processing_id": row_dict['processing_id'],
                    "document_id": row_dict['document_id'],
                    "document_name": row_dict.get('document_name', 'Unknown Document'),
                    "status": row_dict['status'],
                    "created_at": row_dict['created_at'],
                    "updated_at": row_dict.get('updated_at'),
                    "result_data": result_data,
                    "error": row_dict.get('error')
                })
            
            return JSONResponse({
                "history": history,
                "total_count": len(history)
            })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving processing history: {str(e)}")


@app.delete("/api/user/processing-history/clear")
async def clear_user_processing_history(user: dict = Depends(get_current_user)):
    """Clear all processing history for the current user."""
    try:
        from config.database import get_db_connection
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM processing_jobs WHERE user_id = ?
            ''', (user["username"],))
            
            deleted_count = cursor.rowcount
            conn.commit()
            
            return JSONResponse({
                "message": f"Successfully cleared {deleted_count} processing records",
                "deleted_count": deleted_count
            })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing processing history: {str(e)}")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
