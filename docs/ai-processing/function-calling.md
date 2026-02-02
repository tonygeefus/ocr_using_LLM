# 🔧 Function Calling Patterns

> **OpenAI Function Calling Implementation Guide**

## 📋 Overview

This document details the function calling patterns, schema generation, and implementation strategies used in the OCR Document Processing System for structured AI responses.

---

## 🎯 Function Calling Architecture

### **Function Calling Flow**

```
┌─────────────────────────────────────────────────────────────────┐
│                    Function Calling Pipeline                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────┐ │
│  │   Schema        │    │   AI API        │    │  Response   │ │
│  │  Generation     │    │   Call          │    │  Processing │ │
│  │                 │    │                 │    │             │ │
│  │ • Dynamic       │    │ • GPT-4 Vision  │    │ • Parse     │ │
│  │   Schema        │    │ • Function      │    │ • Validate  │ │
│  │ • Field Types   │    │   Enforcement   │    │ • Convert   │ │
│  │ • Validation    │    │ • Structured    │    │ • Return    │ │
│  │   Rules         │    │   Response      │    │   Data      │ │
│  └─────────────────┘    └─────────────────┘    └─────────────┘ │
│           │                       │                       │    │
│           │ 1. Generate Schema    │ 2. Call with Schema   │    │
│           ├──────────────────────►├──────────────────────►│    │
│           │                       │                       │    │
│           │                       │ 3. Function Response  │    │
│           │◄──────────────────────┼──────────────────────◄│    │
│           │                       │                       │    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Core Function Definitions

### **1. Enhanced Field Extraction Function**

```python
def get_enhanced_field_extraction_function():
    """Get function schema for enhanced field extraction."""
    return {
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
```

### **2. Data Extraction Function**

```python
def get_data_extraction_function(fields: List[EnhancedDocumentField]):
    """Generate data extraction function schema based on field configuration."""
    
    # Generate dynamic schema based on fields
    schema = generate_extraction_schema(fields)
    
    return {
        "name": "extract_structured_document_data",
        "description": "Extract structured data from document according to field configuration",
        "parameters": {
            "type": "object",
            "properties": {
                "extracted_data": schema
            },
            "required": ["extracted_data"]
        }
    }
```

---

## 🎨 Dynamic Schema Generation

### **Schema Generator Implementation**

```python
class FunctionSchemaGenerator:
    """Generate JSON schemas for function calling based on field configurations."""
    
    def __init__(self):
        self.schema_cache = {}
    
    def generate_extraction_schema(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate extraction schema for given fields."""
        
        # Create cache key
        cache_key = self._create_cache_key(fields)
        
        if cache_key in self.schema_cache:
            return self.schema_cache[cache_key]
        
        # Generate schema
        schema = self._build_schema_recursive(fields)
        
        # Cache result
        self.schema_cache[cache_key] = schema
        
        return schema
    
    def _build_schema_recursive(self, fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Recursively build schema for complex field structures."""
        
        properties = {}
        required_fields = []
        
        for field in fields:
            field_schema = self._generate_field_schema(field)
            properties[field.json_key] = field_schema
            
            if field.is_required:
                required_fields.append(field.json_key)
        
        return {
            "type": "object",
            "properties": properties,
            "required": required_fields
        }
    
    def _generate_field_schema(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        """Generate schema for individual field."""
        
        if field.field_type == FieldType.SIMPLE:
            return self._generate_simple_field_schema(field)
        elif field.field_type == FieldType.ARRAY:
            return self._generate_array_field_schema(field)
        elif field.field_type == FieldType.NESTED_OBJECT:
            return self._generate_nested_field_schema(field)
        else:
            return {"type": "string"}  # Fallback
    
    def _generate_simple_field_schema(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        """Generate schema for simple fields."""
        
        type_mapping = {
            DataType.STRING: "string",
            DataType.NUMBER: "number",
            DataType.CURRENCY: "string",  # Currency stored as string
            DataType.DATE: "string",      # Date stored as string
            DataType.BOOLEAN: "boolean"
        }
        
        schema = {
            "type": type_mapping.get(field.data_type, "string"),
            "description": field.description or field.human_name
        }
        
        # Add format hints for specific data types
        if field.data_type == DataType.DATE:
            schema["format"] = "date"
        elif field.data_type == DataType.CURRENCY:
            schema["pattern"] = r"^\$?[\d,]+\.?\d*$"
        
        return schema
    
    def _generate_array_field_schema(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        """Generate schema for array fields."""
        
        if not field.array_fields:
            return {
                "type": "array",
                "items": {"type": "string"},
                "description": field.description or field.human_name
            }
        
        # Generate schema for array items
        item_schema = self._build_schema_recursive(field.array_fields)
        
        return {
            "type": "array",
            "items": item_schema,
            "description": field.description or field.human_name,
            "minItems": 0
        }
    
    def _generate_nested_field_schema(self, field: EnhancedDocumentField) -> Dict[str, Any]:
        """Generate schema for nested object fields."""
        
        if not field.nested_fields:
            return {
                "type": "object",
                "description": field.description or field.human_name
            }
        
        # Generate schema for nested fields
        nested_schema = self._build_schema_recursive(field.nested_fields)
        
        return {
            **nested_schema,
            "description": field.description or field.human_name
        }
    
    def _create_cache_key(self, fields: List[EnhancedDocumentField]) -> str:
        """Create cache key for field configuration."""
        field_signatures = []
        
        for field in fields:
            signature = f"{field.json_key}:{field.field_type.value}:{field.data_type.value}"
            if field.array_fields:
                signature += f":array({len(field.array_fields)})"
            if field.nested_fields:
                signature += f":nested({len(field.nested_fields)})"
            field_signatures.append(signature)
        
        return "|".join(sorted(field_signatures))
```

---

## 📊 Schema Examples

### **Purchase Requisition Schema**

```json
{
  "name": "extract_structured_document_data",
  "description": "Extract structured data from document according to field configuration",
  "parameters": {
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
            "format": "date",
            "description": "Document Date"
          },
          "department": {
            "type": "string",
            "description": "Requesting Department"
          },
          "requestor": {
            "type": "string",
            "description": "Person Making Request"
          },
          "vendor": {
            "type": "string",
            "description": "Vendor Name"
          },
          "justification": {
            "type": "string",
            "description": "Business Justification"
          },
          "line_items": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "item_number": {
                  "type": "number",
                  "description": "Line Item Number"
                },
                "description": {
                  "type": "string",
                  "description": "Item Description"
                },
                "quantity": {
                  "type": "number",
                  "description": "Quantity Requested"
                },
                "unit": {
                  "type": "string",
                  "description": "Unit of Measure"
                },
                "price": {
                  "type": "string",
                  "pattern": "^\\$?[\\d,]+\\.?\\d*$",
                  "description": "Unit Price"
                },
                "value": {
                  "type": "string",
                  "pattern": "^\\$?[\\d,]+\\.?\\d*$",
                  "description": "Total Value"
                }
              },
              "required": ["item_number", "description", "quantity", "price"]
            },
            "description": "Line Items",
            "minItems": 0
          },
          "subtotal": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Subtotal Amount"
          },
          "tax": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Tax Amount"
          },
          "total": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Total Amount"
          },
          "approvers": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "approver_name": {
                  "type": "string",
                  "description": "Approver Name"
                },
                "approval_date": {
                  "type": "string",
                  "format": "date",
                  "description": "Approval Date"
                }
              },
              "required": ["approver_name", "approval_date"]
            },
            "description": "Approvers",
            "minItems": 0
          }
        },
        "required": ["pr_id", "date", "line_items", "total"]
      }
    },
    "required": ["extracted_data"]
  }
}
```

### **Invoice Schema**

```json
{
  "name": "extract_structured_document_data",
  "description": "Extract structured data from document according to field configuration",
  "parameters": {
    "type": "object",
    "properties": {
      "extracted_data": {
        "type": "object",
        "properties": {
          "invoice_number": {
            "type": "string",
            "description": "Invoice Number"
          },
          "invoice_date": {
            "type": "string",
            "format": "date",
            "description": "Invoice Date"
          },
          "due_date": {
            "type": "string",
            "format": "date",
            "description": "Payment Due Date"
          },
          "vendor": {
            "type": "object",
            "properties": {
              "vendor_name": {
                "type": "string",
                "description": "Vendor Name"
              },
              "vendor_address": {
                "type": "string",
                "description": "Vendor Address"
              },
              "vendor_phone": {
                "type": "string",
                "description": "Vendor Phone"
              },
              "vendor_email": {
                "type": "string",
                "description": "Vendor Email"
              }
            },
            "required": ["vendor_name"],
            "description": "Vendor Information"
          },
          "bill_to": {
            "type": "object",
            "properties": {
              "company_name": {
                "type": "string",
                "description": "Company Name"
              },
              "address": {
                "type": "string",
                "description": "Billing Address"
              },
              "city": {
                "type": "string",
                "description": "City"
              },
              "state": {
                "type": "string",
                "description": "State"
              },
              "zip_code": {
                "type": "string",
                "description": "ZIP Code"
              }
            },
            "required": ["company_name", "address"],
            "description": "Bill To Information"
          },
          "line_items": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "item_code": {
                  "type": "string",
                  "description": "Item Code"
                },
                "description": {
                  "type": "string",
                  "description": "Item Description"
                },
                "quantity": {
                  "type": "number",
                  "description": "Quantity"
                },
                "unit_price": {
                  "type": "string",
                  "pattern": "^\\$?[\\d,]+\\.?\\d*$",
                  "description": "Unit Price"
                },
                "total_price": {
                  "type": "string",
                  "pattern": "^\\$?[\\d,]+\\.?\\d*$",
                  "description": "Total Price"
                }
              },
              "required": ["description", "quantity", "unit_price"]
            },
            "description": "Invoice Line Items",
            "minItems": 1
          },
          "subtotal": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Subtotal"
          },
          "tax_amount": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Tax Amount"
          },
          "total_amount": {
            "type": "string",
            "pattern": "^\\$?[\\d,]+\\.?\\d*$",
            "description": "Total Amount"
          }
        },
        "required": ["invoice_number", "invoice_date", "vendor", "line_items", "total_amount"]
      }
    },
    "required": ["extracted_data"]
  }
}
```

---

## 🔄 Function Call Processing

### **Response Handler Implementation**

```python
class FunctionCallProcessor:
    """Process function call responses from AI API."""
    
    def __init__(self):
        self.validator = ResponseValidator()
    
    def process_function_response(self, ai_response: Dict[str, Any], expected_function: str) -> Dict[str, Any]:
        """Process and validate function call response."""
        
        try:
            # Extract function call data
            function_data = self._extract_function_data(ai_response)
            
            if not function_data:
                raise ValueError("No function call found in AI response")
            
            # Validate function name
            if function_data.get("name") != expected_function:
                raise ValueError(f"Expected function '{expected_function}', got '{function_data.get('name')}'")
            
            # Parse arguments
            arguments = self._parse_function_arguments(function_data.get("arguments", ""))
            
            # Validate response structure
            validation_result = self.validator.validate_response(arguments, expected_function)
            
            if not validation_result.is_valid:
                raise ValueError(f"Response validation failed: {validation_result.errors}")
            
            return arguments
            
        except Exception as e:
            print(f"Error processing function response: {e}")
            raise
    
    def _extract_function_data(self, ai_response: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract function call data from AI response."""
        
        # Handle different response formats
        if ai_response.get("function_call"):
            return ai_response["function_call"]
        elif ai_response.get("tool_calls"):
            tool_calls = ai_response["tool_calls"]
            if tool_calls and len(tool_calls) > 0:
                return tool_calls[0].get("function", {})
        
        return None
    
    def _parse_function_arguments(self, arguments: str) -> Dict[str, Any]:
        """Parse function arguments from JSON string."""
        
        try:
            if isinstance(arguments, str):
                return json.loads(arguments)
            elif isinstance(arguments, dict):
                return arguments
            else:
                raise ValueError(f"Invalid arguments type: {type(arguments)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse function arguments: {e}")


class ResponseValidator:
    """Validate function call responses against expected schemas."""
    
    def validate_response(self, response: Dict[str, Any], function_name: str) -> ValidationResult:
        """Validate response against function schema."""
        
        errors = []
        
        if function_name == "extract_enhanced_document_fields":
            errors.extend(self._validate_field_extraction_response(response))
        elif function_name == "extract_structured_document_data":
            errors.extend(self._validate_data_extraction_response(response))
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
    
    def _validate_field_extraction_response(self, response: Dict[str, Any]) -> List[str]:
        """Validate field extraction response."""
        
        errors = []
        
        # Check required fields
        required_fields = ["document_type", "structure_complexity", "extracted_fields"]
        for field in required_fields:
            if field not in response:
                errors.append(f"Missing required field: {field}")
        
        # Validate extracted fields
        extracted_fields = response.get("extracted_fields", [])
        if not isinstance(extracted_fields, list):
            errors.append("extracted_fields must be an array")
        else:
            for i, field in enumerate(extracted_fields):
                field_errors = self._validate_extracted_field(field, f"field[{i}]")
                errors.extend(field_errors)
        
        return errors
    
    def _validate_extracted_field(self, field: Dict[str, Any], context: str) -> List[str]:
        """Validate individual extracted field."""
        
        errors = []
        
        # Check required field properties
        required_props = ["human_name", "json_key", "field_type", "data_type"]
        for prop in required_props:
            if prop not in field:
                errors.append(f"{context}: Missing required property '{prop}'")
        
        # Validate field_type
        valid_field_types = ["simple", "array", "nested_object"]
        if field.get("field_type") not in valid_field_types:
            errors.append(f"{context}: Invalid field_type '{field.get('field_type')}'")
        
        # Validate data_type
        valid_data_types = ["string", "number", "currency", "date", "boolean"]
        if field.get("data_type") not in valid_data_types:
            errors.append(f"{context}: Invalid data_type '{field.get('data_type')}'")
        
        # Validate array fields
        if field.get("field_type") == "array":
            if "array_fields" not in field:
                errors.append(f"{context}: Array field must have 'array_fields' property")
            elif not isinstance(field["array_fields"], list):
                errors.append(f"{context}: 'array_fields' must be an array")
        
        # Validate nested fields
        if field.get("field_type") == "nested_object":
            if "nested_fields" not in field:
                errors.append(f"{context}: Nested object field must have 'nested_fields' property")
            elif not isinstance(field["nested_fields"], list):
                errors.append(f"{context}: 'nested_fields' must be an array")
        
        return errors
    
    def _validate_data_extraction_response(self, response: Dict[str, Any]) -> List[str]:
        """Validate data extraction response."""
        
        errors = []
        
        if "extracted_data" not in response:
            errors.append("Missing required field: extracted_data")
        elif not isinstance(response["extracted_data"], dict):
            errors.append("extracted_data must be an object")
        
        return errors


@dataclass
class ValidationResult:
    """Result of response validation."""
    is_valid: bool
    errors: List[str]
```

---

## 🎯 Function Call Enforcement

### **Ensuring Function Usage**

```python
class FunctionCallEnforcer:
    """Ensure AI uses function calling correctly."""
    
    def __init__(self):
        self.retry_count = 0
        self.max_retries = 3
    
    def enforce_function_call(self, messages: List[Dict], functions: List[Dict], ai_processor) -> Dict[str, Any]:
        """Enforce function calling with retries."""
        
        for attempt in range(self.max_retries):
            try:
                # Add enforcement to system message
                enhanced_messages = self._add_function_enforcement(messages, functions, attempt)
                
                # Call AI API
                response = ai_processor._call_sap_llm_api(enhanced_messages, functions)
                
                # Validate function usage
                if self._has_function_call(response):
                    return response
                else:
                    print(f"Attempt {attempt + 1}: AI did not use function calling")
                    if attempt < self.max_retries - 1:
                        continue
                    else:
                        raise ValueError("AI failed to use function calling after maximum retries")
                        
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise e
                print(f"Attempt {attempt + 1} failed: {e}")
        
        raise ValueError("Function call enforcement failed")
    
    def _add_function_enforcement(self, messages: List[Dict], functions: List[Dict], attempt: int) -> List[Dict]:
        """Add function enforcement to messages."""
        
        enforcement_levels = [
            "IMPORTANT: Use the provided function to structure your response.",
            "CRITICAL: You MUST use the function provided. Do not respond without function calling.",
            "MANDATORY: Function calling is required. Your response will be invalid without it."
        ]
        
        enhanced_messages = messages.copy()
        
        # Add enforcement to system message
        if enhanced_messages and enhanced_messages[0]["role"] == "system":
            enforcement = enforcement_levels[min(attempt, len(enforcement_levels) - 1)]
            enhanced_messages[0]["content"] += f"\n\n{enforcement}"
            
            if functions:
                function_name = functions[0]["name"]
                enhanced_messages[0]["content"] += f"\n\nUSE FUNCTION: {function_name}"
        
        return enhanced_messages
    
    def _has_function_call(self, response: Dict[str, Any]) -> bool:
        """Check if response contains function call."""
        
        return (
            response.get("function_call") is not None or
            (response.get("tool_calls") and len(response["tool_calls"]) > 0)
        )
```

---

## 📊 Performance Optimization

### **Schema Caching**

```python
class SchemaCache:
    """Cache generated schemas for performance."""
    
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
        self.access_count = {}
    
    def get_schema(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cached schema."""
        
        if cache_key in self.cache:
            self.access_count[cache_key] = self.access_count.get(cache_key, 0) + 1
            return self.cache[cache_key]
        
        return None
    
    def set_schema(self, cache_key: str, schema: Dict[str, Any]) -> None:
        """Cache schema with LRU eviction."""
        
        if len(self.cache) >= self.max_size:
            self._evict_lru()
        
        self.cache[cache_key] = schema
        self.access_count[cache_key] = 1
    
    def _evict_lru(self) -> None:
        """Evict least recently used schema."""
        
        if not self.access_count:
            return
        
        lru_key = min(self.access_count.keys(), key=lambda k: self.access_count[k])
        del self.cache[lru_key]
        del self.access_count[lru_key]
```

---

## 🔍 Debugging & Monitoring

### **Function Call Analytics**

```python
class FunctionCallAnalytics:
    """Monitor and analyze function call performance."""
    
    def __init__(self):
        self.call_history = []
        self.success_rate = {}
        self.error_patterns = {}
    
    def log_function_call(self, function_name: str, success: bool, response_time: float, error: str = None):
        """Log function call for analytics."""
        
        call_record = {
            "function_name": function_name,
            "success": success,
            "response_time": response_time,
            "timestamp": datetime.now().isoformat(),
            "error": error
        }
        
        self.call_history.append(call_record)
        
        # Update success rate
        if function_name not in self.success_rate:
            self.success_rate[function_name] = {"total": 0, "successful": 0}
        
        self.success_rate[function_name]["total"] += 1
        if success:
            self.success_rate[function_name]["successful"] += 1
        
        # Track error patterns
        if error:
            if function_name not in self.error_patterns:
                self.error_patterns[function_name] = {}
            
            error_key = str(error)[:100]  # Truncate long errors
            self.error_patterns[function_name][error_key] = self.error_patterns[function_name].get(error_key, 0) + 1
    
    def get_analytics_report(self) -> Dict[str, Any]:
        """Generate analytics report."""
        
        report = {
            "total_calls": len(self.call_history),
            "success_rates": {},
            "average_response_times": {},
            "common_errors": {}
        }
        
        # Calculate success rates
        for function_name, stats in self.success_rate.items():
            report["success_rates"][function_name] = {
                "rate": stats["successful"] / stats["total"] if stats["total"] > 0 else 0,
                "total_calls": stats["total"],
                "successful_calls": stats["successful"]
            }
        
        # Calculate average response times
        function_times = {}
        for call in self.call_history:
            func_name = call["function_name"]
            if func_name not in function_times:
                function_times[func_name] = []
            function_times[func_name].append(call["response_time"])
        
        for func_name, times in function_times.items():
            report["average_response_times"][func_name] = sum(times) / len(times)
        
        # Include common errors
        report["common_errors"] = self.error_patterns
        
        return report
```

---

## 📚 Best Practices

### **✅ Function Calling Best Practices**

1. **Schema Design**
   - Use specific, descriptive field names
   - Include validation patterns for structured data
   - Provide clear descriptions for all fields
   - Use appropriate data types and constraints

2. **Error Handling**
   - Implement retry logic for failed function calls
   - Validate responses against expected schemas
   - Provide meaningful error messages
   - Log failures for analysis

3. **Performance**
   - Cache generated schemas
   - Use efficient schema generation algorithms
   - Monitor response times and success rates
   - Optimize for common use cases

4. **Enforcement**
   - Use strong function calling enforcement in prompts
   - Implement fallback mechanisms
   - Validate function usage before processing
   - Provide clear function requirements

### **❌ Common Pitfalls**

1. **Schema Issues**
   - Overly complex schemas that confuse AI
   - Missing required field definitions
   - Inconsistent data type specifications
   - Circular references in recursive schemas

2. **Response Handling**
   - Not validating function call responses
   - Assuming AI will always use functions
   - Ignoring partial or malformed responses
   - Poor error recovery strategies

---

## 🔗
