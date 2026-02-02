# 🧠 AI Processing Pipeline - Field Extraction

> **Comprehensive Guide to AI-Powered Document Field Extraction**

## 📋 Overview

This document details the AI processing pipeline used for intelligent field extraction from documents, including the enhanced mode processing, recursive field handling, and dynamic schema generation.

---

## 🏗️ Processing Pipeline Architecture

### **High-Level Processing Flow**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Document      │    │   AI Field      │    │   Data          │
│   Upload        │    │   Extraction    │    │   Validation    │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          │ 1. Base64 Encode     │ 4. GPT-4 Vision      │ 7. Pydantic
          │ 2. Image Preprocess  │ 5. Function Calling  │ 8. Schema Valid
          │ 3. Prompt Engineer   │ 6. Response Parse    │ 9. Type Convert
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Processing Service                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  Image          │  │  AI Processor   │  │  Field          │ │
│  │  Processing     │  │  Service        │  │  Validator      │ │
│  │                 │  │                 │  │                 │ │
│  │ • Base64 Conv   │  │ • SAP BTP API   │  │ • Type Check    │ │
│  │ • Format Valid  │  │ • Prompt Mgmt   │  │ • Structure Val │ │
│  │ • Size Check    │  │ • Function Call │  │ • Data Clean    │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
          │                      │                      │
          │ 10. Store Config     │ 11. Process Docs     │ 12. Return Data
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Database      │    │   Background    │    │   Webhook       │
│   Storage       │    │   Processing    │    │   Notification  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🎯 Enhanced Field Extraction Process

### **Two-Phase Processing Model**

The system uses a two-phase approach for document processing:

#### **Phase 1: Field Discovery & Configuration**
```python
def extract_enhanced_fields_from_sample(self, image_base64: str, document_type: str = None) -> Dict[str, Any]:
    """Extract enhanced fields with complex structures from sample document."""
    
    # 1. Image preprocessing
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]

    # 2. Context-aware prompt generation
    prompts = prompt_manager.get_field_extraction_prompts(document_type)

    # 3. Enhanced system prompt with explicit instructions
    enhanced_system_prompt = f"""
    {prompts["system_prompt"]}

    CRITICAL: You MUST use the extract_enhanced_document_fields function.
    
    For Purchase Requisitions, you MUST identify:
    1. Header fields as 'simple' type (PR ID, Date, Department, etc.)
    2. Line items table as 'array' type with nested fields
    3. Summary fields as 'simple' type (Subtotal, Tax, Total)
    4. Approval sections as 'array' or 'nested_object' type
    """

    # 4. Vision API message construction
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
                    "text": f"{prompts['user_prompt']} Use extract_enhanced_document_fields function only!"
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

    # 5. Function calling with structured schema
    functions = [self._get_field_extraction_function_schema()]
    ai_response = self._call_sap_llm_api(messages, functions)
    
    # 6. Process and validate AI response
    return self._process_field_extraction_response(ai_response)
```

#### **Phase 2: Data Extraction from Documents**
```python
def extract_enhanced_data_from_document(self, image_base64: str, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
    """Extract data from document using enhanced field configuration."""
    
    # 1. Image preprocessing
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    
    # 2. Format field structure for AI prompt
    field_structure = prompt_manager.format_field_structure_for_prompt([field.dict() for field in fields])
    
    # 3. Get enhanced data extraction prompts
    prompts = prompt_manager.get_enhanced_data_extraction_prompts(field_structure)
    
    # 4. Construct extraction messages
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

    # 5. Generate dynamic function schema
    function_schema = self._generate_extraction_function_schema(fields)
    functions = [
        {
            "name": "extract_structured_document_data",
            "description": "Extract structured data from document according to field configuration",
            "parameters": function_schema
        }
    ]

    # 6. Call AI API and process response
    ai_response = self._call_sap_llm_api(messages, functions)
    return self._extract_data_from_response(ai_response)
```

---

## 🔧 Field Type Processing

### **Enhanced Field Type System**

The system supports three main field types with recursive processing:

#### **1. Simple Fields**
```python
class SimpleField:
    """Simple field processing for single values."""
    
    def process(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        schema_type = "string"
        if field.data_type == DataType.NUMBER:
            schema_type = "number"
        elif field.data_type == DataType.BOOLEAN:
            schema_type = "boolean"
        
        return {
            "type": schema_type,
            "description": field.description or field.human_name
        }
```

#### **2. Array Fields**
```python
class ArrayField:
    """Array field processing for repeating structures."""
    
    def process(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        if not field.array_fields:
            return {"type": "array", "items": {"type": "string"}}
        
        # Process array item schema recursively
        item_properties = {}
        required_fields = []
        
        for array_field in field.array_fields:
            item_properties[array_field.json_key] = self._process_field_recursively(array_field)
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
```

#### **3. Nested Object Fields**
```python
class NestedObjectField:
    """Nested object field processing for hierarchical structures."""
    
    def process(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        if not field.nested_fields:
            return {"type": "object"}
        
        # Process nested field schema recursively
        nested_properties = {}
        required_fields = []
        
        for nested_field in field.nested_fields:
            nested_properties[nested_field.json_key] = self._process_field_recursively(nested_field)
            if nested_field.is_required:
                required_fields.append(nested_field.json_key)
        
        return {
            "type": "object",
            "properties": nested_properties,
            "required": required_fields,
            "description": field.description or field.human_name
        }
```

---

## 🎨 Dynamic Schema Generation

### **Recursive Schema Builder**

The system generates JSON schemas dynamically based on field configurations:

```python
def _generate_extraction_function_schema(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
    """Generate JSON schema for extraction function based on field configuration."""
    
    def generate_field_schema(field: EnhancedDocumentField) -> Dict[str, Any]:
        """Recursively generate schema for any field type."""
        
        if field.field_type == FieldType.SIMPLE:
            return SimpleField().process(field)
        elif field.field_type == FieldType.ARRAY:
            return ArrayField().process(field)
        elif field.field_type == FieldType.NESTED_OBJECT:
            return NestedObjectField().process(field)
        else:
            return {"type": "string"}  # Fallback
    
    # Build complete schema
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
```

### **Schema Examples**

#### **Purchase Requisition Schema**
```json
{
  "type": "object",
  "properties": {
    "extracted_data": {
      "type": "object",
      "properties": {
        "pr_id": {
          "type": "string",
          "description": "Purchase Requisition ID"
        },
        "date": {
          "type": "string",
          "description": "Document Date"
        },
        "line_items": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "item_number": {"type": "number"},
              "description": {"type": "string"},
              "quantity": {"type": "number"},
              "unit": {"type": "string"},
              "price": {"type": "string"},
              "value": {"type": "string"}
            },
            "required": ["item_number", "description", "quantity", "price"]
          },
          "description": "Line Items"
        },
        "approvers": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "approver_name": {"type": "string"},
              "approval_date": {"type": "string"}
            },
            "required": ["approver_name", "approval_date"]
          },
          "description": "Approvers"
        },
        "total": {
          "type": "string",
          "description": "Total Amount"
        }
      },
      "required": ["pr_id", "date", "line_items", "total"]
    }
  },
  "required": ["extracted_data"]
}
```

---

## 🔄 Field Processing Workflow

### **Enhanced Field Processing Pipeline**

```python
def _process_enhanced_field(self, field_data: Dict[str, Any]) -> Optional[EnhancedDocumentField]:
    """Process and validate enhanced field data from AI response."""
    try:
        # 1. Clean and validate json_key
        json_key = field_data.get('json_key', '').lower().replace(' ', '_')
        json_key = ''.join(c if c.isalnum() or c == '_' else '' for c in json_key)
        json_key = json_key.strip('_')
        
        if not json_key or not field_data.get('human_name'):
            return None
        
        # 2. Fix data_type if AI incorrectly used field_type values
        data_type = field_data.get('data_type', 'string')
        if data_type in ['nested_object', 'array', 'simple']:
            data_type = 'string'  # Default to string for invalid data types
        
        # 3. Create base field
        field = EnhancedDocumentField(
            human_name=field_data['human_name'],
            json_key=json_key,
            field_type=FieldType(field_data.get('field_type', 'simple')),
            data_type=DataType(data_type),
            description=field_data.get('description', ''),
            is_required=field_data.get('is_required', True)
        )
        
        # 4. Process array fields recursively
        if field.field_type == FieldType.ARRAY and field_data.get('array_fields'):
            array_fields = []
            for array_field_data in field_data['array_fields']:
                array_field = self._process_enhanced_field(array_field_data)
                if array_field:
                    array_fields.append(array_field)
            field.array_fields = array_fields
            print(f"Processed array field '{field.human_name}' with {len(array_fields)} sub-fields")
        
        # 5. Process nested fields recursively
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
```

---

## 📊 Data Type Handling

### **Supported Data Types**

The system supports multiple data types with automatic conversion:

```python
class DataType(str, Enum):
    """Data type enumeration with processing rules."""
    STRING = "string"      # Text values, default type
    NUMBER = "number"      # Numeric values without currency
    CURRENCY = "currency"  # Money amounts with currency symbols
    DATE = "date"         # Date values in various formats
    BOOLEAN = "boolean"   # True/false values
```

### **Data Type Processing**

```python
class DataTypeProcessor:
    """Process and validate different data types."""
    
    def process_string(self, value: Any) -> str:
        """Process string values."""
        if value is None:
            return "N/A"
        return str(value).strip()
    
    def process_number(self, value: Any) -> Union[int, float, str]:
        """Process numeric values."""
        if value is None:
            return "N/A"
        
        # Try to convert to number
        try:
            if '.' in str(value):
                return float(value)
            else:
                return int(value)
        except (ValueError, TypeError):
            return str(value)
    
    def process_currency(self, value: Any) -> str:
        """Process currency values."""
        if value is None:
            return "N/A"
        
        # Preserve currency formatting
        return str(value).strip()
    
    def process_date(self, value: Any) -> str:
        """Process date values."""
        if value is None:
            return "N/A"
        
        # Preserve date formatting as provided by AI
        return str(value).strip()
    
    def process_boolean(self, value: Any) -> bool:
        """Process boolean values."""
        if value is None:
            return False
        
        if isinstance(value, bool):
            return value
        
        # Convert string representations
        str_value = str(value).lower().strip()
        return str_value in ['true', 'yes', '1', 'on', 'enabled']
```

---

## 🔍 Validation & Error Handling

### **Field Validation Pipeline**

```python
class FieldValidator:
    """Validate extracted field data."""
    
    def validate_field_structure(self, fields: List[EnhancedDocumentField]) -> List[str]:
        """Validate the overall field structure."""
        issues = []
        
        # Check for duplicate json_keys
        json_keys = set()
        for field in fields:
            if field.json_key in json_keys:
                issues.append(f"Duplicate json_key found: {field.json_key}")
            json_keys.add(field.json_key)
        
        # Validate array fields
        for field in fields:
            if field.field_type == FieldType.ARRAY:
                if not field.array_fields:
                    issues.append(f"Array field '{field.human_name}' has no array_fields defined")
                else:
                    # Recursively validate array fields
                    array_issues = self.validate_field_structure(field.array_fields)
                    issues.extend([f"Array field '{field.human_name}': {issue}" for issue in array_issues])
        
        # Validate nested object fields
        for field in fields:
            if field.field_type == FieldType.NESTED_OBJECT:
                if not field.nested_fields:
                    issues.append(f"Nested object field '{field.human_name}' has no nested_fields defined")
                else:
                    # Recursively validate nested fields
                    nested_issues = self.validate_field_structure(field.nested_fields)
                    issues.extend([f"Nested field '{field.human_name}': {issue}" for issue in nested_issues])
        
        return issues
    
    def validate_extracted_data(self, data: Dict[str, Any], fields: List[EnhancedDocumentField]) -> List[str]:
        """Validate extracted data against field configuration."""
        issues = []
        
        for field in fields:
            field_value = data.get(field.json_key)
            
            # Check required fields
            if field.is_required and (field_value is None or field_value == "N/A"):
                issues.append(f"Required field '{field.human_name}' is missing or empty")
            
            # Validate field type
            if field_value is not None and field_value != "N/A":
                type_issues = self._validate_field_type(field, field_value)
                issues.extend(type_issues)
        
        return issues
    
    def _validate_field_type(self, field: EnhancedDocumentField, value: Any) -> List[str]:
        """Validate field type-specific constraints."""
        issues = []
        
        if field.field_type == FieldType.ARRAY:
            if not isinstance(value, list):
                issues.append(f"Array field '{field.human_name}' should be a list, got {type(value)}")
            else:
                # Validate array items
                for i, item in enumerate(value):
                    if field.array_fields and isinstance(item, dict):
                        item_issues = self.validate_extracted_data(item, field.array_fields)
                        issues.extend([f"Array item {i}: {issue}" for issue in item_issues])
        
        elif field.field_type == FieldType.NESTED_OBJECT:
            if not isinstance(value, dict):
                issues.append(f"Nested object field '{field.human_name}' should be a dict, got {type(value)}")
            else:
                # Validate nested object
                if field.nested_fields:
                    nested_issues = self.validate_extracted_data(value, field.nested_fields)
                    issues.extend(nested_issues)
        
        return issues
```

---

## 📈 Performance Optimization

### **Processing Optimization Strategies**

1. **Prompt Optimization**: Minimize token usage while maintaining accuracy
2. **Schema Caching**: Cache generated schemas for reuse
3. **Parallel Processing**: Process multiple fields concurrently where possible
4. **Response Validation**: Early validation to catch errors quickly

```python
class ProcessingOptimizer:
    """Optimize AI processing performance."""
    
    def __init__(self):
        self.schema_cache = {}
        self.prompt_cache = {}
    
    def get_cached_schema(self, fields_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached schema for field configuration."""
        return self.schema_cache.get(fields_hash)
    
    def cache_schema(self, fields_hash: str, schema: Dict[str, Any]) -> None:
        """Cache generated schema."""
        self.schema_cache[fields_hash] = schema
    
    def optimize_prompt(self, prompt: str) -> str:
        """Optimize prompt for token efficiency."""
        # Remove redundant whitespace
        prompt = ' '.join(prompt.split())
        
        # Cache optimized prompts
        prompt_hash = hash(prompt)
        if prompt_hash in self.prompt_cache:
            return self.prompt_cache[prompt_hash]
        
        self.prompt_cache[prompt_hash] = prompt
        return prompt
```

---

## 🔗 Integration Points

### **Service Integration**

The field extraction system integrates with multiple services:

1. **Prompt Manager**: Context-aware prompt generation
2. **JSON Structure Generator**: Sample structure generation
3. **Document Service**: Configuration storage and retrieval
4. **Processing Service**: Async job management
5. **Webhook Service**: Result notifications

```python
class FieldExtractionOrchestrator:
    """Orchestrate field extraction across services."""
    
    def __init__(self):
        self.ai_processor = ai_processor
        self.prompt_manager = prompt_manager
        self.json_generator = json_structure_generator
        self.validator = FieldValidator()
        self.optimizer = ProcessingOptimizer()
    
    def extract_fields_from_sample(self, image_base64: str, document_type: str) -> Dict[str, Any]:
        """Orchestrate complete field extraction process."""
        
        # 1. Optimize and prepare prompts
        prompts = self.prompt_manager.get_field_extraction_prompts(document_type)
        optimized_prompt = self.optimizer.optimize_prompt(prompts["system_prompt"])
        
        # 2. Extract fields using AI
        extraction_result = self.ai_processor.extract_enhanced_fields_from_sample(
            image_base64, document_type
        )
        
        # 3. Validate extracted fields
        validation_issues = self.validator.validate_field_structure(extraction_result["fields"])
        if validation_issues:
            print(f"Field validation issues: {validation_issues}")
        
        # 4. Generate sample JSON structure
        sample_structure = self.json_generator.generate_sample_structure(extraction_result["fields"])
        extraction_result["sample_json_structure"] = sample_structure
        
        return extraction_result
```

---

## 📚 Related Documentation

- [SAP BTP Integration](../integrations/sap-btp-integration.md)
- [Prompt Engineering Guide](prompt-engineering.md)
- [Function Calling Patterns](function-calling.md)
- [System Architecture](../architecture/system-architecture.md)

---

**Document Maintained By**: OCR Document Processing Team  
**Last Updated**: December 2025  
**Next Review**: March 2026
