"""
SAP BTP AI service integration for document processing.
"""
import json
import base64
import requests
from typing import List, Dict, Any, Optional
from config.settings import settings
from src.services.prompt_manager import prompt_manager
from src.models.schemas import EnhancedDocumentField, FieldType, DataType
from src.services.json_structure_generator import json_structure_generator


class SAPAIProcessor:
    """SAP BTP AI service processor."""
    
    def __init__(self):
        self.access_token = None
        self._initialize_token()
    
    def _initialize_token(self):
        """Initialize SAP BTP access token."""
        try:
            params = {"grant_type": "client_credentials"}
            response = requests.post(
                f"{settings.SAP_AUTH_URL}/oauth/token",
                auth=(settings.SAP_CLIENT_ID, settings.SAP_CLIENT_SECRET),
                params=params
            )
            response.raise_for_status()
            self.access_token = response.json()["access_token"]
            print("SAP BTP LLM API initialized successfully.")
        except Exception as e:
            print(f"Error initializing SAP BTP LLM API: {e}")
            self.access_token = None
    
    def _call_sap_llm_api(self, messages: List[Dict], functions: Optional[List[Dict]] = None) -> Optional[Dict]:
        """Call SAP BTP LLM API with function calling."""
        if not self.access_token:
            raise Exception("SAP BTP API not initialized")
        
        headers = {
            'AI-Resource-Group': settings.RESOURCE_GROUP_ID,
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.access_token}',
        }

        data = {
            "messages": messages,
            "max_tokens": 2000,
            "temperature": 0.1
        }

        if functions:
            data["functions"] = functions
            data["function_call"] = {"name": functions[0]["name"]}  # Force specific function call

        response = requests.post(settings.DEPLOYMENT_URL, headers=headers, data=json.dumps(data))
        print(f"SAP API Response: {response.text}")
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]
        else:
            raise Exception(f"Error in API call: {response.status_code}, {response.text}")
    
    
    
    def extract_enhanced_fields_from_sample(self, image_base64: str, document_type: str = None) -> Dict[str, Any]:
        """Extract enhanced fields with complex structures from sample document."""
        # Preprocess the base64 image
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]

        # Get enhanced prompts with document type context
        prompts = prompt_manager.get_field_extraction_prompts(document_type)

        # Enhanced system prompt with explicit instructions
        enhanced_system_prompt = f"""
{prompts["system_prompt"]}

CRITICAL: You MUST use the extract_enhanced_document_fields function to analyze this document.
DO NOT use extract_document_fields - that is for simple documents only.

For Purchase Requisitions, you MUST identify:
1. Header fields as 'simple' type (PR ID, Date, Department, Requestor, Vendor, etc.)
2. Line items table as 'array' type with nested fields for each column
3. Summary fields as 'simple' type (Subtotal, Tax, Total)
4. Any approval sections as 'array' or 'nested_object' type

EXAMPLE for line items:
- Field name: "Line Items"
- Field type: "array" 
- Array fields: [item_number, description, quantity, unit, price, value]
"""

        messages = [
            {
                "role": "system", 
                "content": enhanced_system_prompt
            },
            {
                "role": "user", 
                "content": [
                    {
                        "type": "text",
                        "text": f"{prompts['user_prompt']} IMPORTANT: Use extract_enhanced_document_fields function only!"
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}",
                        }
                    }
                ]
            }
        ]

        functions = [
            {
                "name": "extract_enhanced_document_fields",
                "description": "REQUIRED: Extract document fields with complex structure detection for enhanced mode",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "document_type": {
                            "type": "string",
                            "description": "Detected document type (e.g., purchase_requisition, invoice, receipt)"
                        },
                        "structure_complexity": {
                            "type": "string",
                            "enum": ["simple", "complex_with_arrays", "nested_structure"],
                            "description": "Document structure complexity level"
                        },
                        "confidence_score": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "Confidence in field extraction (0-1)"
                        },
                        "extracted_fields": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "human_name": {"type": "string"},
                                    "json_key": {"type": "string"},
                                    "field_type": {
                                        "type": "string",
                                        "enum": ["simple", "array", "nested_object"]
                                    },
                                    "data_type": {
                                        "type": "string",
                                        "enum": ["string", "number", "currency", "date", "boolean"]
                                    },
                                    "description": {"type": "string"},
                                    "is_required": {"type": "boolean"},
                                    "array_fields": {
                                        "type": "array",
                                        "items": {"$ref": "#"}
                                    },
                                    "nested_fields": {
                                        "type": "array",
                                        "items": {"$ref": "#"}
                                    }
                                },
                                "required": ["human_name", "json_key", "field_type", "data_type"]
                            }
                        },
                        "suggestions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "AI suggestions for field optimization"
                        }
                    },
                    "required": ["document_type", "structure_complexity", "extracted_fields"]
                }
            }
        ]

        try:
            ai_response = self._call_sap_llm_api(messages, functions)
            
            # Handle both function_call and tool_calls formats
            function_call_data = None
            if ai_response and ai_response.get("function_call"):
                function_call_data = ai_response["function_call"]["arguments"]
            elif ai_response and ai_response.get("tool_calls"):
                function_call_data = ai_response["tool_calls"][0]["function"]["arguments"]
            
            if function_call_data:
                extraction_result = json.loads(function_call_data)
                
                # Validate that we have the required fields
                if not extraction_result.get('extracted_fields'):
                    raise Exception("AI did not return any extracted fields")
                
                # Process and validate the enhanced fields
                processed_fields = []
                for field_data in extraction_result.get('extracted_fields', []):
                    processed_field = self._process_enhanced_field(field_data)
                    if processed_field:
                        processed_fields.append(processed_field)
                
                if not processed_fields:
                    raise Exception("No valid fields could be processed from AI response")
                
                # Generate sample JSON structure
                sample_structure = json_structure_generator.generate_sample_structure(processed_fields)
                
                return {
                    "document_type": extraction_result.get("document_type", "unknown"),
                    "structure_complexity": extraction_result.get("structure_complexity", "simple"),
                    "confidence_score": extraction_result.get("confidence_score", 0.8),
                    "fields": processed_fields,
                    "sample_json_structure": sample_structure,
                    "suggestions": extraction_result.get("suggestions", [])
                }
            else:
                raise Exception("AI did not use function calling as expected. Please try again.")

        except Exception as e:
            print(f"Enhanced field extraction error: {e}")
            raise Exception(f"Enhanced field extraction failed: {str(e)}")
    
    def _process_enhanced_field(self, field_data: Dict[str, Any]) -> Optional[EnhancedDocumentField]:
        """Process and validate enhanced field data from AI response."""
        try:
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
                    array_field = self._process_enhanced_field(array_field_data)
                    if array_field:
                        array_fields.append(array_field)
                field.array_fields = array_fields
                print(f"Processed array field '{field.human_name}' with {len(array_fields)} sub-fields")
            
            # Process nested fields if present
            if field.field_type == FieldType.NESTED_OBJECT and field_data.get('nested_fields'):
                nested_fields = []
                for nested_field_data in field_data['nested_fields']:
                    nested_field = self._process_enhanced_field(nested_field_data)
                    if nested_field:
                        nested_fields.append(nested_field)
                field.nested_fields = nested_fields
                print(f"Processed nested field '{field.human_name}' with {len(nested_fields)} sub-fields")
            
            return field
            
        except Exception as e:
            print(f"Error processing enhanced field '{field_data.get('human_name', 'unknown')}': {e}")
            return None
    
    def extract_enhanced_data_from_document(self, image_base64: str, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Extract data from document using enhanced field configuration."""
        if not fields:
            return {}
        
        # Preprocess the base64 image
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]
        
        # Format field structure for AI prompt
        field_structure = prompt_manager.format_field_structure_for_prompt([field.dict() for field in fields])
        
        # Get enhanced prompts
        prompts = prompt_manager.get_enhanced_data_extraction_prompts(field_structure)
        
        messages = [
            {
                "role": "system", 
                "content": prompts["system_prompt"]
            },
            {
                "role": "user", 
                "content": [
                    {
                        "type": "text",
                        "text": prompts["user_prompt"]
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}",
                        }
                    }
                ]
            }
        ]

        # Generate function schema based on field structure
        function_schema = self._generate_extraction_function_schema(fields)
        
        functions = [
            {
                "name": "extract_structured_document_data",
                "description": "Extract structured data from document according to field configuration",
                "parameters": function_schema
            }
        ]

        try:
            ai_response = self._call_sap_llm_api(messages, functions)

            if ai_response and ai_response.get("function_call"):
                raw_extracted_data = json.loads(ai_response["function_call"]["arguments"])
                return raw_extracted_data.get("extracted_data", {})
            else:
                # Return empty structure matching field configuration
                return self._generate_empty_structure(fields)

        except Exception as e:
            print(f"Enhanced document processing error: {e}")
            raise Exception(f"Enhanced document processing failed: {str(e)}")
    
    def _generate_extraction_function_schema(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate JSON schema for extraction function based on field configuration."""
        def generate_field_schema(field: EnhancedDocumentField) -> Dict[str, Any]:
            if field.field_type == FieldType.SIMPLE:
                schema_type = "string"
                if field.data_type == DataType.NUMBER:
                    schema_type = "number"
                elif field.data_type == DataType.BOOLEAN:
                    schema_type = "boolean"
                
                return {"type": schema_type, "description": field.description or field.human_name}
            
            elif field.field_type == FieldType.ARRAY:
                if field.array_fields:
                    item_properties = {}
                    required_fields = []
                    for array_field in field.array_fields:
                        item_properties[array_field.json_key] = generate_field_schema(array_field)
                        if array_field.is_required:
                            required_fields.append(array_field.json_key)
                    
                    return {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": item_properties,
                            "required": required_fields
                        },
                        "description": field.description or field.human_name
                    }
                else:
                    return {"type": "array", "items": {"type": "string"}}
            
            elif field.field_type == FieldType.NESTED_OBJECT:
                if field.nested_fields:
                    nested_properties = {}
                    required_fields = []
                    for nested_field in field.nested_fields:
                        nested_properties[nested_field.json_key] = generate_field_schema(nested_field)
                        if nested_field.is_required:
                            required_fields.append(nested_field.json_key)
                    
                    return {
                        "type": "object",
                        "properties": nested_properties,
                        "required": required_fields,
                        "description": field.description or field.human_name
                    }
                else:
                    return {"type": "object"}
            
            return {"type": "string"}
        
        properties = {}
        required_fields = []
        
        for field in fields:
            properties[field.json_key] = generate_field_schema(field)
            if field.is_required:
                required_fields.append(field.json_key)
        
        return {
            "type": "object",
            "properties": {
                "extracted_data": {
                    "type": "object",
                    "properties": properties,
                    "required": required_fields
                }
            },
            "required": ["extracted_data"]
        }
    
    def _generate_empty_structure(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate empty structure matching field configuration."""
        result = {}
        
        for field in fields:
            if field.field_type == FieldType.SIMPLE:
                result[field.json_key] = "N/A"
            elif field.field_type == FieldType.ARRAY:
                result[field.json_key] = []
            elif field.field_type == FieldType.NESTED_OBJECT:
                result[field.json_key] = {}
        
        return result


# Global AI processor instance
ai_processor = SAPAIProcessor()
