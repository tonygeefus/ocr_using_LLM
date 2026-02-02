"""
Universal bias-free AI processor with semantic field recognition.
"""
import json
import base64
import requests
from typing import List, Dict, Any, Optional
from config.settings import settings
from src.services.universal_prompt_manager import universal_prompt_manager, BiasAnalysis
from src.models.schemas import EnhancedDocumentField, FieldType, DataType
from src.services.json_structure_generator import json_structure_generator


class UniversalAIProcessor:
    """Universal bias-free SAP BTP AI service processor."""
    
    def __init__(self):
        self.access_token = None
        self.semantic_field_cache = {}
        self.bias_detection_enabled = True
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
            print("Universal SAP BTP LLM API initialized successfully.")
        except Exception as e:
            print(f"Error initializing SAP BTP LLM API: {e}")
            self.access_token = None
    
    def _call_sap_llm_api(self, messages: List[Dict], functions: Optional[List[Dict]] = None) -> Optional[Dict]:
        """Call SAP BTP LLM API with function calling and bias monitoring."""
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
            "temperature": 0.1  # Low temperature for consistent, unbiased results
        }

        if functions:
            data["functions"] = functions
            data["function_call"] = {"name": functions[0]["name"]}

        # Log API call for bias analysis if enabled
        if self.bias_detection_enabled:
            self._log_api_call_for_bias_analysis(messages, functions)

        response = requests.post(settings.DEPLOYMENT_URL, headers=headers, data=json.dumps(data))
        print(f"Universal SAP API Response: {response.text}")
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]
        else:
            raise Exception(f"Error in API call: {response.status_code}, {response.text}")
    
    def _log_api_call_for_bias_analysis(self, messages: List[Dict], functions: Optional[List[Dict]] = None):
        """Log API calls for bias analysis and monitoring."""
        try:
            # Extract system prompt for bias analysis
            system_message = next((msg for msg in messages if msg.get("role") == "system"), None)
            if system_message and self.bias_detection_enabled:
                bias_analysis = universal_prompt_manager.detect_prompt_bias(system_message.get("content", ""))
                if bias_analysis.level.value != "low":
                    print(f"⚠️  BIAS DETECTED - Level: {bias_analysis.level.value}")
                    print(f"   Indicators: {', '.join(bias_analysis.indicators[:3])}")
                    print(f"   Recommendations: {bias_analysis.recommendations[0] if bias_analysis.recommendations else 'None'}")
        except Exception as e:
            print(f"Bias analysis logging error: {e}")
    
    def extract_universal_fields_from_sample(self, image_base64: str, document_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extract fields using universal semantic analysis without document type bias."""
        # Preprocess the base64 image
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]

        # Get universal prompts with dynamic context
        prompts = universal_prompt_manager.get_enhanced_universal_extraction_prompts()

        # Enhanced universal system prompt
        universal_system_prompt = f"""
{prompts["system_prompt"]}

UNIVERSAL SEMANTIC ANALYSIS INSTRUCTIONS:
- Identify fields by their business function and semantic meaning
- Do not assume specific field names, formats, or layouts
- Adapt to various terminologies and naming conventions
- Focus on data relationships and structural patterns
- Provide universal field descriptions that work across document types

CRITICAL: You MUST use the extract_enhanced_document_fields function to analyze this document.
DO NOT make assumptions about document type - let the content guide your analysis.
"""

        messages = [
            {
                "role": "system", 
                "content": universal_system_prompt
            },
            {
                "role": "user", 
                "content": [
                    {
                        "type": "text",
                        "text": f"{prompts['user_prompt']} IMPORTANT: Use extract_enhanced_document_fields function with semantic field recognition!"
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
                "description": "REQUIRED: Extract document fields using universal semantic analysis",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "document_type": {
                            "type": "string",
                            "description": "Inferred document type based on content analysis (avoid assumptions)"
                        },
                        "structure_complexity": {
                            "type": "string",
                            "enum": ["simple", "structured", "complex"],
                            "description": "Document structure complexity based on data relationships"
                        },
                        "confidence_score": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "Confidence in semantic field extraction (0-1)"
                        },
                        "semantic_patterns": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Detected semantic patterns (e.g., 'transactional', 'approval-based', 'informational')"
                        },
                        "extracted_fields": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "human_name": {"type": "string", "description": "Universal human-readable field name"},
                                    "json_key": {"type": "string", "description": "Semantic JSON key based on business function"},
                                    "field_type": {
                                        "type": "string",
                                        "enum": ["simple", "array", "nested_object"]
                                    },
                                    "data_type": {
                                        "type": "string",
                                        "enum": ["string", "number", "currency", "date", "boolean"]
                                    },
                                    "semantic_category": {
                                        "type": "string",
                                        "description": "Semantic category (e.g., 'document_identifier', 'requester_information')"
                                    },
                                    "description": {"type": "string", "description": "Universal field description"},
                                    "is_required": {"type": "boolean"},
                                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                                    "array_fields": {
                                        "type": "array",
                                        "items": {"$ref": "#"}
                                    },
                                    "nested_fields": {
                                        "type": "array",
                                        "items": {"$ref": "#"}
                                    }
                                },
                                "required": ["human_name", "json_key", "field_type", "data_type", "semantic_category"]
                            }
                        },
                        "universality_score": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "Score indicating how universally applicable the extraction is"
                        },
                        "suggestions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "AI suggestions for improving universal applicability"
                        }
                    },
                    "required": ["document_type", "structure_complexity", "extracted_fields", "semantic_patterns"]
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
                
                # Process and validate the universal fields
                processed_fields = []
                for field_data in extraction_result.get('extracted_fields', []):
                    processed_field = self._process_universal_field(field_data)
                    if processed_field:
                        processed_fields.append(processed_field)
                
                if not processed_fields:
                    raise Exception("No valid fields could be processed from AI response")
                
                # Generate semantic field mapping
                semantic_mapping = universal_prompt_manager.generate_semantic_field_mapping(
                    [field.dict() for field in processed_fields]
                )
                
                # Generate sample JSON structure
                sample_structure = json_structure_generator.generate_sample_structure(processed_fields)
                
                # Validate universality
                validation_result = universal_prompt_manager.validate_extraction_universality({
                    "fields": [field.dict() for field in processed_fields]
                })
                
                result = {
                    "document_type": extraction_result.get("document_type", "unknown"),
                    "structure_complexity": extraction_result.get("structure_complexity", "simple"),
                    "confidence_score": extraction_result.get("confidence_score", 0.8),
                    "semantic_patterns": extraction_result.get("semantic_patterns", []),
                    "fields": processed_fields,
                    "sample_json_structure": sample_structure,
                    "suggestions": extraction_result.get("suggestions", []),
                    "universality_score": extraction_result.get("universality_score", 0.8),
                    "semantic_mapping": semantic_mapping,
                    "validation_result": validation_result
                }
                
                # Cache semantic patterns for future use
                self._cache_semantic_patterns(result)
                
                return result
            else:
                raise Exception("AI did not use function calling as expected. Please try again.")

        except Exception as e:
            print(f"Universal field extraction error: {e}")
            raise Exception(f"Universal field extraction failed: {str(e)}")
    
    def _process_universal_field(self, field_data: Dict[str, Any]) -> Optional[EnhancedDocumentField]:
        """Process and validate universal field data with semantic enhancement."""
        try:
            # Clean and validate json_key using semantic understanding
            json_key = field_data.get('json_key', '').lower().replace(' ', '_')
            json_key = ''.join(c if c.isalnum() or c == '_' else '' for c in json_key)
            json_key = json_key.strip('_')
            
            if not json_key or not field_data.get('human_name'):
                return None
            
            # Enhance json_key with semantic category if available
            semantic_category = field_data.get('semantic_category', '')
            if semantic_category and not any(cat in json_key for cat in semantic_category.split('_')):
                # Prefix with semantic category for better universality
                json_key = f"{semantic_category}_{json_key}" if json_key not in semantic_category else semantic_category
            
            # Validate and fix data_type
            data_type = field_data.get('data_type', 'string')
            if data_type in ['nested_object', 'array', 'simple']:
                data_type = 'string'  # Default to string for invalid data types
            
            # Create base field with semantic enhancement
            field = EnhancedDocumentField(
                human_name=field_data['human_name'],
                json_key=json_key,
                field_type=FieldType(field_data.get('field_type', 'simple')),
                data_type=DataType(data_type),
                description=field_data.get('description', ''),
                is_required=field_data.get('is_required', True)
            )
            
            # Add semantic metadata if available
            if hasattr(field, 'semantic_category'):
                field.semantic_category = semantic_category
            if hasattr(field, 'confidence'):
                field.confidence = field_data.get('confidence', 0.8)
            
            # Process array fields with semantic understanding
            if field.field_type == FieldType.ARRAY and field_data.get('array_fields'):
                array_fields = []
                for array_field_data in field_data['array_fields']:
                    array_field = self._process_universal_field(array_field_data)
                    if array_field:
                        array_fields.append(array_field)
                field.array_fields = array_fields
                print(f"Processed universal array field '{field.human_name}' with {len(array_fields)} semantic sub-fields")
            
            # Process nested fields with semantic understanding
            if field.field_type == FieldType.NESTED_OBJECT and field_data.get('nested_fields'):
                nested_fields = []
                for nested_field_data in field_data['nested_fields']:
                    nested_field = self._process_universal_field(nested_field_data)
                    if nested_field:
                        nested_fields.append(nested_field)
                field.nested_fields = nested_fields
                print(f"Processed universal nested field '{field.human_name}' with {len(nested_fields)} semantic sub-fields")
            
            return field
            
        except Exception as e:
            print(f"Error processing universal field '{field_data.get('human_name', 'unknown')}': {e}")
            return None
    
    def extract_universal_data_from_document(self, image_base64: str, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Extract data using universal semantic field matching."""
        if not fields:
            return {}
        
        # Preprocess the base64 image
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]
        
        # Format field structure for universal AI prompt
        field_structure = self._format_universal_field_structure([field.dict() for field in fields])
        
        # Get universal data extraction prompts
        prompts = universal_prompt_manager.get_universal_data_extraction_prompts(field_structure)
        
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

        # Generate universal function schema
        function_schema = self._generate_universal_extraction_function_schema(fields)
        
        functions = [
            {
                "name": "extract_structured_document_data",
                "description": "Extract structured data using universal semantic field matching",
                "parameters": function_schema
            }
        ]

        try:
            ai_response = self._call_sap_llm_api(messages, functions)

            if ai_response and ai_response.get("function_call"):
                raw_extracted_data = json.loads(ai_response["function_call"]["arguments"])
                extracted_data = raw_extracted_data.get("extracted_data", {})
                
                # Post-process extracted data for semantic consistency
                processed_data = self._post_process_extracted_data(extracted_data, fields)
                
                return processed_data
            else:
                # Return empty structure matching field configuration
                return self._generate_empty_universal_structure(fields)

        except Exception as e:
            print(f"Universal document processing error: {e}")
            raise Exception(f"Universal document processing failed: {str(e)}")
    
    def _format_universal_field_structure(self, fields: List[Dict[str, Any]]) -> str:
        """Format field structure with universal semantic information."""
        def format_universal_field(field, indent=0):
            indent_str = "  " * indent
            human_name = field.get('human_name', 'Unknown')
            json_key = field.get('json_key', 'unknown')
            semantic_category = field.get('semantic_category', 'general')
            
            field_info = f"{indent_str}- {human_name} ({json_key}) [Semantic: {semantic_category}]"
            
            field_type = field.get('field_type')
            
            if field_type == 'simple':
                field_info += f" [Simple {field.get('data_type', 'string')}]"
            elif field_type == 'array':
                field_info += f" [Array - Repeating Pattern]"
                if field.get('array_fields'):
                    field_info += "\n" + "\n".join(
                        format_universal_field(sub_field, indent + 1) 
                        for sub_field in field.get('array_fields', [])
                    )
            elif field_type == 'nested_object':
                field_info += f" [Nested Object - Grouped Data]"
                if field.get('nested_fields'):
                    field_info += "\n" + "\n".join(
                        format_universal_field(sub_field, indent + 1) 
                        for sub_field in field.get('nested_fields', [])
                    )
            
            return field_info
        
        if not fields:
            return "No fields specified"
        
        structure_lines = []
        for field in fields:
            structure_lines.append(format_universal_field(field))
        
        return "\n".join(structure_lines)
    
    def _generate_universal_extraction_function_schema(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate universal JSON schema for extraction function."""
        def generate_universal_field_schema(field: EnhancedDocumentField) -> Dict[str, Any]:
            if field.field_type == FieldType.SIMPLE:
                schema_type = "string"
                if field.data_type == DataType.NUMBER:
                    schema_type = "number"
                elif field.data_type == DataType.BOOLEAN:
                    schema_type = "boolean"
                
                return {
                    "type": schema_type, 
                    "description": f"{field.description or field.human_name} (Semantic: {getattr(field, 'semantic_category', 'general')})"
                }
            
            elif field.field_type == FieldType.ARRAY:
                if field.array_fields:
                    item_properties = {}
                    required_fields = []
                    for array_field in field.array_fields:
                        item_properties[array_field.json_key] = generate_universal_field_schema(array_field)
                        if array_field.is_required:
                            required_fields.append(array_field.json_key)
                    
                    return {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": item_properties,
                            "required": required_fields
                        },
                        "description": f"{field.description or field.human_name} (Universal repeating pattern)"
                    }
                else:
                    return {"type": "array", "items": {"type": "string"}}
            
            elif field.field_type == FieldType.NESTED_OBJECT:
                if field.nested_fields:
                    nested_properties = {}
                    required_fields = []
                    for nested_field in field.nested_fields:
                        nested_properties[nested_field.json_key] = generate_universal_field_schema(nested_field)
                        if nested_field.is_required:
                            required_fields.append(nested_field.json_key)
                    
                    return {
                        "type": "object",
                        "properties": nested_properties,
                        "required": required_fields,
                        "description": f"{field.description or field.human_name} (Universal grouped data)"
                    }
                else:
                    return {"type": "object"}
            
            return {"type": "string"}
        
        properties = {}
        required_fields = []
        
        for field in fields:
            properties[field.json_key] = generate_universal_field_schema(field)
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
    
    def _post_process_extracted_data(self, extracted_data: Dict[str, Any], fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Post-process extracted data for semantic consistency and validation."""
        processed_data = {}
        
        for field in fields:
            field_value = extracted_data.get(field.json_key)
            
            if field_value is not None:
                # Apply semantic validation and normalization
                processed_value = self._normalize_field_value(field_value, field)
                processed_data[field.json_key] = processed_value
            else:
                # Handle missing fields with appropriate defaults
                if field.field_type == FieldType.SIMPLE:
                    processed_data[field.json_key] = "N/A"
                elif field.field_type == FieldType.ARRAY:
                    processed_data[field.json_key] = []
                elif field.field_type == FieldType.NESTED_OBJECT:
                    processed_data[field.json_key] = {}
        
        return processed_data
    
    def _normalize_field_value(self, value: Any, field: EnhancedDocumentField) -> Any:
        """Normalize field value based on semantic understanding."""
        if field.data_type == DataType.CURRENCY:
            # Normalize currency values
            if isinstance(value, str):
                # Remove currency symbols and normalize
                import re
                normalized = re.sub(r'[^\d.,]', '', value)
                try:
                    return float(normalized.replace(',', ''))
                except ValueError:
                    return value
        elif field.data_type == DataType.DATE:
            # Normalize date formats
            if isinstance(value, str):
                # Basic date normalization (can be enhanced)
                return value.strip()
        
        return value
    
    def _generate_empty_universal_structure(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate empty structure for universal fields."""
        result = {}
        
        for field in fields:
            if field.field_type == FieldType.SIMPLE:
                result[field.json_key] = "N/A"
            elif field.field_type == FieldType.ARRAY:
                result[field.json_key] = []
            elif field.field_type == FieldType.NESTED_OBJECT:
                result[field.json_key] = {}
        
        return result
    
    def _cache_semantic_patterns(self, extraction_result: Dict[str, Any]) -> None:
        """Cache semantic patterns for improved future processing."""
        try:
            document_type = extraction_result.get("document_type", "unknown")
            semantic_patterns = extraction_result.get("semantic_patterns", [])
            
            if document_type != "unknown" and semantic_patterns:
                self.semantic_field_cache[document_type] = {
                    "patterns": semantic_patterns,
                    "fields": [field.dict() for field in extraction_result.get("fields", [])],
                    "universality_score": extraction_result.get("universality_score", 0.8)
                }
        except Exception as e:
            print(f"Error caching semantic patterns: {e}")
    
    def get_bias_analysis_report(self) -> Dict[str, Any]:
        """Generate comprehensive bias analysis report."""
        return {
            "bias_detection_enabled": self.bias_detection_enabled,
            "semantic_categories_count": len(universal_prompt_manager._semantic_mappings),
            "cached_patterns_count": len(self.semantic_field_cache),
            "bias_mitigation_info": universal_prompt_manager.get_bias_mitigation_info(),
            "prompt_info": universal_prompt_manager.get_prompt_info()
        }
    
    def enable_bias_detection(self, enabled: bool = True) -> None:
        """Enable or disable bias detection monitoring."""
        self.bias_detection_enabled = enabled
        print(f"Bias detection {'enabled' if enabled else 'disabled'}")


# Global universal AI processor instance
universal_ai_processor = UniversalAIProcessor()
