# 🔗 SAP BTP AI Services Integration

> **Comprehensive Guide to SAP Business Technology Platform AI Integration**

## 📋 Overview

This document details the integration with SAP BTP AI services, including authentication, API usage, function calling patterns, and best practices for document processing with GPT-4 Vision API.

---

## 🏗️ Integration Architecture

### **SAP BTP AI Services Stack**

```
┌─────────────────────────────────────────────────────────────────┐
│                    SAP BTP AI Core                              │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   AI Launchpad  │  │   Model Mgmt    │  │   Deployment    │ │
│  │                 │  │                 │  │   Management    │ │
│  │ • Model Deploy  │  │ • GPT-4 Models  │  │ • Scaling       │ │
│  │ • Monitoring    │  │ • Version Ctrl  │  │ • Load Balancing│ │
│  │ • Logs & Metrics│  │ • Model Config  │  │ • Health Checks │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ REST API
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                OCR Document Processing System                   │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  OAuth 2.0      │  │  Vision API     │  │  Function       │ │
│  │  Client         │  │  Integration    │  │  Calling        │ │
│  │                 │  │                 │  │                 │ │
│  │ • Token Mgmt    │  │ • Image Upload  │  │ • Schema Gen    │ │
│  │ • Refresh Logic │  │ • Base64 Encode │  │ • Response Parse│ │
│  │ • Error Handling│  │ • Prompt Eng    │  │ • Validation    │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔐 Authentication Implementation

### **OAuth 2.0 Client Credentials Flow**

The system uses OAuth 2.0 client credentials flow for service-to-service authentication:

```python
class SAPAIProcessor:
    def __init__(self):
        self.access_token = None
        self._initialize_token()
    
    def _initialize_token(self):
        """Initialize SAP BTP access token using OAuth 2.0."""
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
```

### **Authentication Flow Diagram**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   OCR System   │    │  SAP BTP Auth   │    │  SAP BTP AI     │
│                │    │    Server       │    │    Service      │
└────────┬────────┘    └────────┬────────┘    └────────┬────────┘
         │                      │                      │
         │ 1. Token Request     │                      │
         │ (Client Credentials) │                      │
         ├─────────────────────►│                      │
         │                      │                      │
         │ 2. Access Token      │                      │
         │◄─────────────────────┤                      │
         │                      │                      │
         │ 3. API Request       │                      │
         │ (Bearer Token)       │                      │
         ├──────────────────────┼─────────────────────►│
         │                      │                      │
         │ 4. API Response      │                      │
         │◄─────────────────────┼──────────────────────┤
         │                      │                      │
         │ 5. Token Refresh     │                      │
         │ (When Expired)       │                      │
         ├─────────────────────►│                      │
```

### **Environment Configuration**

Required environment variables for SAP BTP integration:

```env
# SAP BTP AI Core Configuration
SAP_AI_API_URL=https://your-sap-ai-api-endpoint
SAP_CLIENT_ID=your-client-id
SAP_CLIENT_SECRET=your-client-secret
SAP_AUTH_URL=https://your-sap-auth-endpoint
SAP_IDENTITY_ZONE=your-identity-zone
SAP_IDENTITY_ZONE_ID=your-zone-id
SAP_APP_NAME=your-app-name

# Deployment Configuration
DEPLOYMENT_URL=https://your-sap-deployment-endpoint
RESOURCE_GROUP_ID=default
```

---

## 🎯 Vision API Integration

### **GPT-4 Vision API Usage**

The system leverages GPT-4's vision capabilities for document analysis:

```python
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
        "temperature": 0.1  # Low temperature for consistent results
    }

    if functions:
        data["functions"] = functions
        data["function_call"] = {"name": functions[0]["name"]}

    response = requests.post(settings.DEPLOYMENT_URL, headers=headers, data=json.dumps(data))
    
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]
    else:
        raise Exception(f"Error in API call: {response.status_code}, {response.text}")
```

### **Image Processing Pipeline**

```python
def extract_enhanced_fields_from_sample(self, image_base64: str, document_type: str = None) -> Dict[str, Any]:
    """Extract enhanced fields with complex structures from sample document."""
    
    # 1. Preprocess the base64 image
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]

    # 2. Get context-aware prompts
    prompts = prompt_manager.get_field_extraction_prompts(document_type)

    # 3. Construct vision API message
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

    # 4. Call API with function schema
    ai_response = self._call_sap_llm_api(messages, functions)
    
    # 5. Process and validate response
    return self._process_ai_response(ai_response)
```

---

## 🔧 Function Calling Implementation

### **Dynamic Schema Generation**

The system generates JSON schemas dynamically based on field configurations:

```python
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
        
        elif field.field_type == FieldType.NESTED_OBJECT:
            # Handle nested object schema generation
            pass
    
    # Generate complete schema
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

### **Function Schema Examples**

#### **Simple Document Function Schema**

```json
{
  "name": "extract_enhanced_document_fields",
  "description": "Extract document fields with complex structure detection",
  "parameters": {
    "type": "object",
    "properties": {
      "document_type": {"type": "string"},
      "structure_complexity": {
        "type": "string",
        "enum": ["simple", "complex_with_arrays", "nested_structure"]
      },
      "extracted_fields": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "human_name": {"type": "string"},
            "json_key": {"type": "string"},
            "field_type": {"type": "string", "enum": ["simple", "array", "nested_object"]},
            "data_type": {"type": "string", "enum": ["string", "number", "currency", "date", "boolean"]}
          }
        }
      }
    }
  }
}
```

#### **Complex Document Function Schema**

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
          "pr_id": {"type": "string", "description": "Purchase Requisition ID"},
          "date": {"type": "string", "description": "Document Date"},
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
            }
          },
          "total": {"type": "string", "description": "Total Amount"}
        }
      }
    }
  }
}
```

---

## 🎨 Prompt Engineering

### **Context-Aware Prompt Generation**

The system uses sophisticated prompt engineering for optimal AI performance:

```python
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
```

### **Document Type-Specific Prompts**

The system maintains document type-specific prompts in `config/prompts.json`:

```json
{
  "field_extraction": {
    "system_prompt_template": "You are an advanced document analysis AI specializing in structured business documents...",
    "user_prompt_template": "Carefully analyze this {document_type_hint} document and extract ALL fields..."
  },
  "enhanced_field_extraction": {
    "system_prompt": "You are an expert document analysis AI specialized in identifying complex document structures...",
    "user_prompt": "Analyze this document and extract ALL fields with proper structure classification..."
  }
}
```

---

## 📊 Performance Optimization

### **API Call Optimization**

1. **Token Caching**: Access tokens are cached and reused until expiration
2. **Request Batching**: Multiple field extractions in single API call
3. **Response Caching**: Cache AI responses for identical documents
4. **Error Handling**: Robust retry logic with exponential backoff

```python
def _call_sap_llm_api_with_retry(self, messages: List[Dict], functions: Optional[List[Dict]] = None, max_retries: int = 3) -> Optional[Dict]:
    """Call SAP BTP API with retry logic."""
    for attempt in range(max_retries):
        try:
            return self._call_sap_llm_api(messages, functions)
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            
            # Exponential backoff
            wait_time = 2 ** attempt
            time.sleep(wait_time)
            
            # Refresh token if authentication error
            if "401" in str(e) or "403" in str(e):
                self._initialize_token()
```

### **Cost Optimization Strategies**

1. **Prompt Optimization**: Minimize token usage while maintaining accuracy
2. **Image Compression**: Optimize image size before API calls
3. **Selective Processing**: Process only changed document configurations
4. **Batch Processing**: Group multiple documents for processing

---

## 🔍 Monitoring & Debugging

### **API Response Logging**

```python
def _call_sap_llm_api(self, messages: List[Dict], functions: Optional[List[Dict]] = None) -> Optional[Dict]:
    """Call SAP BTP LLM API with comprehensive logging."""
    
    # Log request details
    print(f"SAP API Request: {len(messages)} messages, {len(functions or [])} functions")
    
    response = requests.post(settings.DEPLOYMENT_URL, headers=headers, data=json.dumps(data))
    
    # Log response details
    print(f"SAP API Response: {response.text}")
    
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]
    else:
        print(f"SAP API Error: {response.status_code}, {response.text}")
        raise Exception(f"Error in API call: {response.status_code}, {response.text}")
```

### **Health Check Integration**

```python
def check_sap_btp_health(self) -> Dict[str, Any]:
    """Check SAP BTP AI service health."""
    try:
        # Simple health check API call
        test_messages = [{"role": "user", "content": "Health check"}]
        response = self._call_sap_llm_api(test_messages)
        
        return {
            "status": "healthy",
            "service": "SAP BTP AI",
            "timestamp": datetime.now().isoformat(),
            "response_time": "< 1s"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "SAP BTP AI",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
```

---

## 🚨 Error Handling

### **Common Error Scenarios**

| Error Type | HTTP Code | Description | Resolution |
|------------|-----------|-------------|------------|
| **Authentication Failed** | 401 | Invalid or expired token | Refresh OAuth token |
| **Authorization Failed** | 403 | Insufficient permissions | Check service key permissions |
| **Rate Limiting** | 429 | Too many requests | Implement exponential backoff |
| **Service Unavailable** | 503 | SAP BTP service down | Retry with circuit breaker |
| **Invalid Request** | 400 | Malformed request payload | Validate request structure |

### **Error Handling Implementation**

```python
def handle_sap_api_error(self, error: Exception, context: str) -> None:
    """Handle SAP BTP API errors with appropriate responses."""
    
    error_message = str(error)
    
    if "401" in error_message:
        print(f"Authentication error in {context}: Refreshing token")
        self._initialize_token()
        
    elif "429" in error_message:
        print(f"Rate limiting in {context}: Implementing backoff")
        time.sleep(60)  # Wait 1 minute
        
    elif "503" in error_message:
        print(f"Service unavailable in {context}: SAP BTP may be down")
        # Implement circuit breaker pattern
        
    else:
        print(f"Unexpected error in {context}: {error_message}")
        
    # Log error for monitoring
    logger.error(f"SAP BTP API Error - Context: {context}, Error: {error_message}")
```

---

## 🔧 Configuration Management

### **Environment-Specific Configuration**

```python
class SAPBTPConfig:
    """SAP BTP configuration management."""
    
    def __init__(self):
        self.api_url = os.getenv('SAP_AI_API_URL')
        self.client_id = os.getenv('SAP_CLIENT_ID')
        self.client_secret = os.getenv('SAP_CLIENT_SECRET')
        self.auth_url = os.getenv('SAP_AUTH_URL')
        self.deployment_url = os.getenv('DEPLOYMENT_URL')
        self.resource_group_id = os.getenv('RESOURCE_GROUP_ID', 'default')
        
        self.validate_configuration()
    
    def validate_configuration(self):
        """Validate required configuration parameters."""
        required_vars = [
            'SAP_AI_API_URL', 'SAP_CLIENT_ID', 'SAP_CLIENT_SECRET',
            'SAP_AUTH_URL', 'DEPLOYMENT_URL'
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
```

---

## 📚 Best Practices

### **Integration Best Practices**

1. **Token Management**
   - Cache access tokens until expiration
   - Implement automatic token refresh
   - Handle token refresh failures gracefully

2. **API Usage**
   - Use appropriate temperature settings (0.1 for consistency)
   - Implement request timeouts
   - Monitor API usage and costs

3. **Error Handling**
   - Implement comprehensive error handling
   - Use circuit breaker pattern for service failures
   - Log all API interactions for debugging

4. **Security**
   - Store credentials securely in environment variables
   - Use HTTPS for all API communications
   - Implement proper access controls

5. **Performance**
   - Optimize image sizes before API calls
   - Use efficient prompt engineering
   - Implement response caching where appropriate

---

## 🔗 Related Documentation

- [AI Processing Pipeline](../ai-processing/field-extraction.md)
- [Prompt Engineering Guide](../ai-processing/prompt-engineering.md)
- [Function Calling Patterns](../ai-processing/function-calling.md)
- [System Architecture](../architecture/system-architecture.md)

---

**Document Maintained By**: OCR Document Processing Team  
**Last Updated**: December 2025  
**Next Review**: March 2026
