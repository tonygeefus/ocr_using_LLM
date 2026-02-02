"""
Document management service.
"""
import json
import uuid
import base64
from datetime import datetime
from typing import List, Dict, Any, Optional
from config.database import get_db_connection
from src.models.schemas import DocumentField, EnhancedDocumentField


class DocumentService:
    """Service for managing enhanced document configurations."""
    
    @staticmethod
    def get_document_configs(user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all enhanced document configurations."""
        return DocumentService.get_enhanced_document_configs(user_id)
    
    @staticmethod
    def get_document_config(document_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific enhanced document configuration."""
        return DocumentService.get_enhanced_document_config(document_id)
    
    @staticmethod
    def delete_document_config(document_id: str) -> bool:
        """Delete a document configuration with cascade deletion of related processing jobs."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # First, delete all related processing jobs (cascade deletion)
            cursor.execute(
                'DELETE FROM processing_jobs WHERE document_id = ?', 
                (document_id,)
            )
            processing_jobs_deleted = cursor.rowcount
            
            # Then delete the document configuration
            cursor.execute(
                'DELETE FROM document_configs WHERE document_id = ?', 
                (document_id,)
            )
            document_deleted = cursor.rowcount > 0
            
            conn.commit()
            
            if document_deleted:
                print(f"Document {document_id} deleted successfully. Also removed {processing_jobs_deleted} related processing jobs.")
            
            return document_deleted
    
    @staticmethod
    def generate_document_name_with_version(document_name: str, existing_documents: List[str]) -> str:
        """Generate a versioned document name."""
        # Count existing documents with the same base name
        same_name_docs = [
            doc for doc in existing_documents 
            if doc.startswith(document_name)
        ]
        
        if not same_name_docs:
            return document_name
        
        # Find the next version number
        versions = []
        for doc in same_name_docs:
            parts = doc.split(' V')
            if len(parts) > 1:
                try:
                    versions.append(int(parts[1]))
                except ValueError:
                    pass
        
        # If versions exist, take the max and increment
        next_version = max(versions) + 1 if versions else 2
        
        return f"{document_name} V{next_version}"
    
    @staticmethod
    def save_enhanced_document_config(
        user_id: str,
        document_name: str,
        webhook: str,
        document_type: str,
        fields: List[EnhancedDocumentField],
        sample_json_structure: Dict[str, Any],
        document_sample: bytes
    ) -> str:
        """Save an enhanced document configuration with complex field structures."""
        document_id = str(uuid.uuid4())
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO document_configs 
                (document_id, user_id, document_name, webhook, fields, created_by, created_at, 
                 document_sample, document_type, field_structure_version, enhanced_fields, sample_json_structure)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                document_id,
                user_id,
                document_name,
                webhook,
                json.dumps([field.dict() for field in fields]),  # Legacy format for compatibility
                user_id,
                datetime.now().isoformat(),
                document_sample,
                document_type,
                "2.0",  # Enhanced version
                json.dumps([field.dict() for field in fields]),  # Enhanced format
                json.dumps(sample_json_structure)
            ))
            conn.commit()
        
        return document_id
    
    @staticmethod
    def get_enhanced_document_config(document_id: str) -> Optional[Dict[str, Any]]:
        """Get an enhanced document configuration with complex field structures."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM document_configs WHERE document_id = ?', (document_id,))
            row = cursor.fetchone()
            
            if row:
                doc = dict(row)
                
                # Parse enhanced fields if available
                if doc.get('enhanced_fields'):
                    try:
                        doc['enhanced_fields'] = json.loads(doc['enhanced_fields'])
                    except (json.JSONDecodeError, TypeError):
                        doc['enhanced_fields'] = []
                
                # Parse sample JSON structure
                if doc.get('sample_json_structure'):
                    try:
                        doc['sample_json_structure'] = json.loads(doc['sample_json_structure'])
                    except (json.JSONDecodeError, TypeError):
                        doc['sample_json_structure'] = {}
                
                # Parse legacy fields for backward compatibility
                try:
                    doc['fields'] = json.loads(doc['fields'])
                except (json.JSONDecodeError, TypeError):
                    doc['fields'] = []
                
                return doc
            
            return None
    
    @staticmethod
    def update_enhanced_document_fields(
        document_id: str, 
        fields: List[EnhancedDocumentField], 
        sample_json_structure: Dict[str, Any]
    ) -> bool:
        """Update enhanced document configuration fields."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE document_configs 
                SET enhanced_fields = ?, sample_json_structure = ?, field_structure_version = ?
                WHERE document_id = ?
            ''', (
                json.dumps([field.dict() for field in fields]),
                json.dumps(sample_json_structure),
                "2.0",
                document_id
            ))
            conn.commit()
            return cursor.rowcount > 0
    
    @staticmethod
    def get_enhanced_document_configs(user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get enhanced document configurations with complex field support."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            if user_id:
                cursor.execute('''
                    SELECT * FROM document_configs 
                    WHERE user_id = ? OR user_id IN (
                        SELECT username FROM users WHERE role = 'admin'
                    )
                ''', (user_id,))
            else:
                cursor.execute('SELECT * FROM document_configs')
            
            rows = cursor.fetchall()
            
            documents = []
            for row in rows:
                doc = dict(row)
                
                # Parse enhanced fields if available
                if doc.get('enhanced_fields'):
                    try:
                        doc['enhanced_fields'] = json.loads(doc['enhanced_fields'])
                    except (json.JSONDecodeError, TypeError):
                        doc['enhanced_fields'] = []
                
                # Parse sample JSON structure
                if doc.get('sample_json_structure'):
                    try:
                        doc['sample_json_structure'] = json.loads(doc['sample_json_structure'])
                    except (json.JSONDecodeError, TypeError):
                        doc['sample_json_structure'] = {}
                
                # Parse legacy fields for backward compatibility
                try:
                    doc['fields'] = json.loads(doc['fields'])
                except (json.JSONDecodeError, TypeError):
                    doc['fields'] = []
                
                documents.append(doc)
            
            return documents
    
    @staticmethod
    def convert_legacy_to_enhanced_fields(legacy_fields: List[Dict[str, Any]]) -> List[EnhancedDocumentField]:
        """Convert legacy field format to enhanced field format."""
        from src.models.schemas import FieldType, DataType
        
        enhanced_fields = []
        for field_data in legacy_fields:
            try:
                enhanced_field = EnhancedDocumentField(
                    human_name=field_data.get('human_name', ''),
                    json_key=field_data.get('json_key', ''),
                    field_type=FieldType.SIMPLE,  # Legacy fields are always simple
                    data_type=DataType.STRING,    # Default to string
                    description=f"Converted from legacy field: {field_data.get('human_name', '')}",
                    is_required=True
                )
                enhanced_fields.append(enhanced_field)
            except Exception as e:
                print(f"Error converting legacy field: {e}")
                continue
        
        return enhanced_fields
    
    @staticmethod
    def is_enhanced_configuration(document_config: Dict[str, Any]) -> bool:
        """Check if a document configuration uses enhanced field structure."""
        version = document_config.get('field_structure_version', '1.0')
        return version == '2.0' and document_config.get('enhanced_fields') is not None


# Global document service instance
document_service = DocumentService()
