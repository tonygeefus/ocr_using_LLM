"""
Pydantic models for request/response validation.
"""
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


class FieldType(str, Enum):
    """Field type enumeration."""
    SIMPLE = "simple"
    ARRAY = "array"
    NESTED_OBJECT = "nested_object"


class DataType(str, Enum):
    """Data type enumeration."""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"
    CURRENCY = "currency"


class EnhancedDocumentField(BaseModel):
    """Enhanced document field model supporting complex structures."""
    human_name: str = Field(..., min_length=1, max_length=100)
    json_key: str = Field(..., min_length=1, max_length=50, pattern=r'^[a-z0-9_]+$')
    field_type: FieldType = Field(default=FieldType.SIMPLE)
    data_type: DataType = Field(default=DataType.STRING)
    description: Optional[str] = Field(None, max_length=200)
    is_required: bool = Field(default=True)
    
    # For array fields
    array_fields: Optional[List['EnhancedDocumentField']] = Field(default=None)
    
    # For nested object fields
    nested_fields: Optional[List['EnhancedDocumentField']] = Field(default=None)
    
    # Validation rules
    min_items: Optional[int] = Field(default=None, ge=0)  # For arrays
    max_items: Optional[int] = Field(default=None, ge=1)  # For arrays
    
    @validator('array_fields')
    def validate_array_fields(cls, v, values):
        """Validate array fields are only present for array type."""
        field_type = values.get('field_type')
        if field_type == FieldType.ARRAY and not v:
            raise ValueError('Array fields must be specified for array field type')
        if field_type != FieldType.ARRAY and v:
            raise ValueError('Array fields can only be specified for array field type')
        return v
    
    @validator('nested_fields')
    def validate_nested_fields(cls, v, values):
        """Validate nested fields are only present for nested object type."""
        field_type = values.get('field_type')
        if field_type == FieldType.NESTED_OBJECT and not v:
            raise ValueError('Nested fields must be specified for nested object field type')
        if field_type != FieldType.NESTED_OBJECT and v:
            raise ValueError('Nested fields can only be specified for nested object field type')
        return v


# Enable forward references for recursive model
EnhancedDocumentField.model_rebuild()


class LoginRequest(BaseModel):
    """Login request model."""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=100)


class LoginResponse(BaseModel):
    """Login response model."""
    username: str
    role: str
    access_token: str
    token_type: str = "bearer"


class User(BaseModel):
    """User model."""
    username: str
    role: str
    created_at: Optional[datetime] = None


class DocumentField(BaseModel):
    """Document field model."""
    human_name: str = Field(..., min_length=1, max_length=100)
    json_key: str = Field(..., min_length=1, max_length=50, pattern=r'^[a-z0-9_]+$')


class DocumentConfigRequest(BaseModel):
    """Document configuration request model."""
    document_name: str = Field(..., min_length=1, max_length=100)
    webhook: str = Field(..., min_length=1, max_length=500)


class DocumentConfigResponse(BaseModel):
    """Document configuration response model."""
    document_id: str
    document_name: str
    webhook: str
    fields: List[DocumentField]
    created_by: str
    created_at: str


class DocumentConfigFinalizeRequest(BaseModel):
    """Document configuration finalize request model."""
    fields: List[DocumentField] = Field(..., min_items=1)


class EnhancedDocumentConfigRequest(BaseModel):
    """Enhanced document configuration request model."""
    document_name: str = Field(..., min_length=1, max_length=100)
    webhook: str = Field(..., min_length=1, max_length=500)
    document_type: Optional[str] = Field(None, max_length=50)  # e.g., "purchase_requisition", "invoice"


class EnhancedDocumentConfigResponse(BaseModel):
    """Enhanced document configuration response model."""
    document_id: str
    document_name: str
    webhook: str
    document_type: Optional[str] = None
    fields: List[EnhancedDocumentField]
    created_by: str
    created_at: str
    sample_json_structure: Dict[str, Any]  # Preview of expected JSON output


class EnhancedDocumentConfigFinalizeRequest(BaseModel):
    """Enhanced document configuration finalize request model."""
    fields: List[EnhancedDocumentField] = Field(..., min_items=1)
    
    @validator('fields')
    def validate_field_structure(cls, v):
        """Validate the overall field structure."""
        if not v:
            raise ValueError('At least one field must be specified')
        
        # Check for duplicate json_keys at the same level
        json_keys = set()
        for field in v:
            if field.json_key in json_keys:
                raise ValueError(f'Duplicate json_key found: {field.json_key}')
            json_keys.add(field.json_key)
        
        return v


class FieldExtractionResponse(BaseModel):
    """Response model for AI field extraction."""
    document_id: str
    document_name: str
    detected_structure: str  # "simple", "complex_with_arrays", "nested_structure"
    fields: List[EnhancedDocumentField]
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    sample_json_structure: Dict[str, Any]
    suggestions: Optional[List[str]] = None  # AI suggestions for improvement


class ProcessingResponse(BaseModel):
    """Document processing response model."""
    processing_id: str
    document_id: str
    document_name: str
    status: str
    message: str
    timestamp: str
    extracted_data: Optional[Dict[str, Any]] = None
    processing_time: Optional[str] = None


class WebhookPayload(BaseModel):
    """Webhook payload model."""
    processing_id: str
    document_id: str
    document_name: str
    status: str
    timestamp: str
    extracted_data: Optional[Dict[str, Any]] = None
    processing_time: Optional[str] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str
    version: str = "1.0.0"


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    error_code: Optional[str] = None
    timestamp: str


class ProcessingAcknowledgment(BaseModel):
    """Processing acknowledgment response model."""
    processing_id: str
    document_id: str
    document_name: str
    status: str = "accepted"
    message: str = "Document processing initiated"
    timestamp: str
    estimated_completion: Optional[str] = None


class ProcessingStatusResponse(BaseModel):
    """Processing status response model."""
    processing_id: str
    document_id: str
    user_id: str
    status: str  # pending, processing, completed, failed
    created_at: str
    updated_at: Optional[str] = None
    result_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
