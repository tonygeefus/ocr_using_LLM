"""
Asynchronous document processing service.
"""
import time
import base64
from datetime import datetime
from typing import Dict, Any
from src.services.ai_processor import ai_processor
from src.services.webhook_service import webhook_service
from src.services.document_service import document_service
from config.database import get_db_connection

# Universal bias-free prompt system imports
from src.services.universal_prompt_manager import universal_prompt_manager
from src.services.universal_ai_processor import universal_ai_processor
from src.services.bias_validator import bias_validator


class ProcessingService:
    """Service for managing asynchronous document processing."""
    
    @staticmethod
    def create_processing_job(
        processing_id: str,
        document_id: str,
        user_id: str,
        file_content: bytes,
        file_type: str
    ) -> bool:
        """Create a new processing job in the database."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO processing_jobs 
                    (processing_id, document_id, user_id, status, created_at, file_content, file_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    processing_id,
                    document_id,
                    user_id,
                    'pending',
                    datetime.now().isoformat(),
                    file_content,
                    file_type
                ))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error creating processing job: {e}")
            return False
    
    @staticmethod
    def update_processing_status(processing_id: str, status: str, result_data: Dict[str, Any] = None, error: str = None) -> bool:
        """Update the status of a processing job."""
        try:
            import json
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE processing_jobs 
                    SET status = ?, updated_at = ?, result_data = ?, error = ?
                    WHERE processing_id = ?
                ''', (
                    status,
                    datetime.now().isoformat(),
                    json.dumps(result_data) if result_data else None,
                    error,
                    processing_id
                ))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating processing status: {e}")
            return False
    
    @staticmethod
    def get_processing_status(processing_id: str) -> Dict[str, Any]:
        """Get the status of a processing job."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT processing_id, document_id, user_id, status, created_at, updated_at, result_data, error
                    FROM processing_jobs 
                    WHERE processing_id = ?
                ''', (processing_id,))
                row = cursor.fetchone()
                
                if row:
                    return dict(row)
                return None
        except Exception as e:
            print(f"Error getting processing status: {e}")
            return None
    
    @staticmethod
    def process_document_async(
        processing_id: str,
        document_id: str,
        file_content: bytes,
        webhook_url: str
    ):
        """
        Process document asynchronously and send webhook notification.
        This function is designed to run in a background task.
        """
        start_time = time.time()
        
        try:
            # Update status to processing
            print(f"Starting document processing for {processing_id}")
            status_updated = ProcessingService.update_processing_status(processing_id, 'processing')
            print(f"Status updated to 'processing': {status_updated}")
            
            # Get document configuration (try enhanced first, then legacy)
            config_entry = document_service.get_enhanced_document_config(document_id)
            if not config_entry:
                config_entry = document_service.get_document_config(document_id)
            
            if not config_entry:
                raise Exception(f"Document configuration not found for ID: {document_id}")
            
            # Process document with AI
            image_base64 = base64.b64encode(file_content).decode('utf-8')
            
            # All documents use enhanced processing
            from src.models.schemas import EnhancedDocumentField, FieldType, DataType
            enhanced_fields = []
            
            # Get enhanced fields from the configuration
            enhanced_fields_data = config_entry.get('enhanced_fields', [])
            
            if not enhanced_fields_data:
                # Fallback to legacy fields and convert them
                fields = config_entry.get('fields', [])
                for field_data in fields:
                    try:
                        if isinstance(field_data, dict):
                            # Convert legacy field to enhanced format
                            enhanced_field = EnhancedDocumentField(
                                human_name=field_data.get('human_name', 'Unknown'),
                                json_key=field_data.get('json_key', 'unknown'),
                                field_type=FieldType.SIMPLE,
                                data_type=DataType.STRING,
                                description='',
                                is_required=True
                            )
                            enhanced_fields.append(enhanced_field)
                    except Exception as e:
                        print(f"Error converting legacy field to enhanced: {e}")
                        continue
            else:
                # Process enhanced fields
                for field_data in enhanced_fields_data:
                    try:
                        if isinstance(field_data, dict):
                            enhanced_field = ProcessingService._create_enhanced_field_from_dict(field_data)
                            if enhanced_field:
                                enhanced_fields.append(enhanced_field)
                        else:
                            enhanced_fields.append(field_data)
                    except Exception as e:
                        print(f"Error processing enhanced field: {e}")
                        continue
            
            # Use enhanced processing for all documents
            if enhanced_fields:
                extracted_data = ai_processor.extract_enhanced_data_from_document(image_base64, enhanced_fields)
            else:
                raise Exception("No valid fields found for processing")
            
            # Calculate processing time
            processing_time = f"{time.time() - start_time:.2f}s"
            
            # Update status to completed
            print(f"AI processing completed for {processing_id}, updating status to 'completed'")
            completion_updated = ProcessingService.update_processing_status(
                processing_id, 
                'completed', 
                extracted_data
            )
            print(f"Status updated to 'completed': {completion_updated}")
            
            # Verify the status was actually updated
            current_status = ProcessingService.get_processing_status(processing_id)
            print(f"Current status in database: {current_status.get('status') if current_status else 'NOT FOUND'}")
            
            # Send success webhook
            try:
                payload = webhook_service.create_success_payload(
                    processing_id=processing_id,
                    document_id=document_id,
                    document_name=config_entry["document_name"],
                    extracted_data=extracted_data,
                    processing_time=processing_time
                )
                
                webhook_success = webhook_service.send_webhook(webhook_url, payload)
                
                if not webhook_success:
                    print(f"Warning: Webhook delivery failed for processing_id: {processing_id}")
                else:
                    print(f"Webhook sent successfully to {webhook_url}")
                
            except Exception as webhook_error:
                print(f"Error sending webhook: {webhook_error}")
                # Don't fail the entire process if webhook fails
            
            print(f"Document processing completed successfully: {processing_id}")
            
        except Exception as e:
            error_message = str(e)
            print(f"Document processing failed: {processing_id}, Error: {error_message}")
            
            # Update status to failed
            ProcessingService.update_processing_status(
                processing_id, 
                'failed', 
                error=error_message
            )
            
            # Send error webhook
            try:
                config_entry = document_service.get_document_config(document_id)
                document_name = config_entry["document_name"] if config_entry else "Unknown Document"
                
                payload = webhook_service.create_error_payload(
                    processing_id=processing_id,
                    document_id=document_id,
                    document_name=document_name,
                    error_message=error_message
                )
                
                webhook_service.send_webhook(webhook_url, payload)
                
            except Exception as webhook_error:
                print(f"Failed to send error webhook: {webhook_error}")
    
    @staticmethod
    def _is_enhanced_field_config(fields) -> bool:
        """Check if the field configuration contains enhanced fields."""
        if not fields or not isinstance(fields, list):
            return False
        
        # Check if any field has enhanced field properties
        for field in fields:
            if isinstance(field, dict):
                # Look for enhanced field indicators
                if (field.get('field_type') in ['array', 'nested_object'] or 
                    'array_fields' in field or 
                    'nested_fields' in field):
                    return True
        
        return False
    
    @staticmethod
    def _create_enhanced_field_from_dict(field_data: Dict[str, Any]):
        """Create an EnhancedDocumentField object from dictionary data."""
        try:
            from src.models.schemas import EnhancedDocumentField, FieldType, DataType
            
            # Clean and validate json_key
            json_key = field_data.get('json_key', '').lower().replace(' ', '_')
            json_key = ''.join(c if c.isalnum() or c == '_' else '' for c in json_key)
            json_key = json_key.strip('_')
            
            if not json_key or not field_data.get('human_name'):
                return None
            
            # Fix data_type if AI incorrectly used field_type values
            data_type = field_data.get('data_type', 'string')
            if data_type in ['nested_object', 'array', 'simple']:
                data_type = 'string'  # Default to string for invalid data types
            
            # Create base field
            field = EnhancedDocumentField(
                human_name=field_data['human_name'],
                json_key=json_key,
                field_type=FieldType(field_data.get('field_type', 'simple')),
                data_type=DataType(data_type),
                description=field_data.get('description', ''),
                is_required=field_data.get('is_required', True)
            )
            
            # Process array fields if present
            if field.field_type == FieldType.ARRAY and field_data.get('array_fields'):
                array_fields = []
                for array_field_data in field_data['array_fields']:
                    array_field = ProcessingService._create_enhanced_field_from_dict(array_field_data)
                    if array_field:
                        array_fields.append(array_field)
                field.array_fields = array_fields
            
            # Process nested fields if present
            if field.field_type == FieldType.NESTED_OBJECT and field_data.get('nested_fields'):
                nested_fields = []
                for nested_field_data in field_data['nested_fields']:
                    nested_field = ProcessingService._create_enhanced_field_from_dict(nested_field_data)
                    if nested_field:
                        nested_fields.append(nested_field)
                field.nested_fields = nested_fields
            
            return field
            
        except Exception as e:
            print(f"Error creating enhanced field from dict: {e}")
            return None


# Global processing service instance
processing_service = ProcessingService()
