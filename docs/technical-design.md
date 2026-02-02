# 🏗️ OCR Document Processing System - Technical Design Document

> **Comprehensive Technical Architecture & Implementation Guide**

## 📋 Document Overview

This technical design document provides a comprehensive overview of the OCR Document Processing System v2.0, detailing the architecture, technologies, design patterns, and implementation strategies used throughout the system.

**Document Version**: 1.0  
**Last Updated**: December 2025  
**Target Audience**: Software Engineers, System Architects, DevOps Engineers

---

## 🎯 System Overview

The OCR Document Processing System is an enterprise-grade, AI-powered document processing platform that enables:

- **Intelligent Field Extraction**: Using SAP BTP AI services with GPT-4 Vision API
- **Complex Document Structures**: Support for arrays, nested objects, and hierarchical data
- **Real-time Processing**: Asynchronous document processing with webhook notifications
- **Role-based Access**: Secure admin and user workflows with JWT authentication
- **Scalable Architecture**: Modular design supporting horizontal scaling

### **🔧 Core Technology Stack**

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Backend Framework** | FastAPI | 0.109.0 | High-performance async web framework |
| **AI Services** | SAP BTP AI Core | GPT-4 | Document analysis and field extraction |
| **Authentication** | JWT + OAuth 2.0 | - | Secure token-based authentication |
| **Database** | SQLite | 3.x | Lightweight relational database |
| **Data Validation** | Pydantic | 2.6.0 | Runtime data validation and serialization |
| **Frontend** | Vanilla JavaScript | ES6+ | Modular client-side application |
| **UI Framework** | Bootstrap | 5.x | Responsive web interface |
| **HTTP Client** | httpx/requests | - | API communication |
| **Background Tasks** | FastAPI BackgroundTasks | - | Async document processing |

---

## 🏛️ System Architecture

### **High-Level Architecture**

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                             │
├─────────────────────────────────────────────────────────────────┤
│  Web Browser (Admin/User Interface)                            │
│  • Bootstrap UI Components                                     │
│  • JavaScript Modules (Auth, Config, Processing)              │
│  • Real-time Status Updates                                    │
└─────────────────┬───────────────────────────────────────────────┘
                  │ HTTPS/REST API
┌─────────────────▼───────────────────────────────────────────────┐
│                    Application Layer                           │
├─────────────────────────────────────────────────────────────────┤
│  FastAPI Application Server                                    │
│  ├── Authentication & Authorization (JWT)                     │
│  ├── API Routes & Request Validation                          │
│  ├── Background Task Processing                               │
│  └── Error Handling & Logging                                 │
└─────────────────┬───────────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────────┐
│                    Business Logic Layer                        │
├─────────────────────────────────────────────────────────────────┤
│  Service Components                                            │
│  ├── AI Processor Service (SAP BTP Integration)               │
│  ├── Document Service (Configuration Management)              │
│  ├── Processing Service (Async Job Management)                │
│  ├── Webhook Service (External Notifications)                 │
│  └── JSON Structure Generator (Schema Generation)             │
└─────────────────┬───────────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────────┐
│                     Data Layer                                 │
├─────────────────────────────────────────────────────────────────┤
│  SQLite Database                                               │
│  ├── Users & Authentication                                   │
│  ├── Document Configurations                                  │
│  ├── Processing Jobs & Status                                 │
│  └── BLOB Storage (Document Files)                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    External Integrations                       │
├─────────────────────────────────────────────────────────────────┤
│  SAP BTP AI Services                                          │
│  ├── OAuth 2.0 Authentication                                 │
│  ├── GPT-4 Vision API                                         │
│  ├── Function Calling                                         │
│  └── Structured Data Extraction                               │
│                                                                │
│  Webhook Endpoints                                             │
│  ├── Success Notifications                                    │
│  ├── Error Notifications                                      │
│  └── Processing Status Updates                                │
└─────────────────────────────────────────────────────────────────┘
```

### **🔄 Data Flow Architecture**

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Admin     │    │  End User   │    │  External   │
│  Workflow   │    │  Workflow   │    │   System    │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       │ 1. Configure     │ 4. Process       │ 7. Receive
       │    Document      │    Document      │    Webhook
       │                  │                  │
       ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Application                        │
│                                                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │    Auth     │  │  Document   │  │ Processing  │    │
│  │  Service    │  │   Service   │  │   Service   │    │
│  │             │  │             │  │             │    │
│  │ • JWT Auth  │  │ • Config    │  │ • Async     │    │
│  │ • Role      │  │   Storage   │  │   Jobs      │    │
│  │   Control   │  │ • Field     │  │ • Status    │    │
│  │             │  │   Validation│  │   Tracking  │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
       │                  │                  │
       │ 2. Store         │ 5. Extract       │ 6. Notify
       │    Config        │    Data          │    Results
       │                  │                  │
       ▼                  ▼                  ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   SQLite    │    │  SAP BTP    │    │  Webhook    │
│  Database   │    │ AI Services │    │   Endpoint  │
│             │    │             │    │             │
│ • Document  │    │ • Vision    │    │ • Success   │
│   Configs   │    │   API       │    │   Payload   │
│ • Processing│    │ • Function  │    │ • Error     │
│   Jobs      │    │   Calling   │    │   Handling  │
│ • User Data │    │ • Schema    │    │ • Retry     │
│             │    │   Generation│    │   Logic     │
└─────────────┘    └─────────────┘    └─────────────┘
```

---

## 🧠 AI Processing Pipeline

### **Enhanced Field Extraction Process**

The system uses a sophisticated AI pipeline for document analysis:

```python
# Core AI Processing Flow
1. Document Upload → Base64 Encoding
2. SAP BTP Authentication → OAuth 2.0 Token
3. Prompt Engineering → Context-Aware Prompts
4. Vision API Call → GPT-4 Function Calling
5. Response Processing → Structured Field Extraction
6. Validation → Pydantic Model Validation
7. Storage → Database Persistence
```

### **Function Calling Architecture**

The system leverages OpenAI's function calling capability for structured data extraction:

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
            "field_type": {
              "type": "string",
              "enum": ["simple", "array", "nested_object"]
            },
            "data_type": {
              "type": "string",
              "enum": ["string", "number", "currency", "date", "boolean"]
            },
            "array_fields": {"type": "array"},
            "nested_fields": {"type": "array"}
          }
        }
      }
    }
  }
}
```

---

## 🗄️ Database Design

### **Entity Relationship Diagram**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     users       │    │document_configs │    │processing_jobs  │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ username (PK)   │◄──┐│ document_id(PK) │◄──┐│processing_id(PK)│
│ password_hash   │   ││ document_name   │   ││ document_id(FK) │
│ role            │   ││ webhook         │   ││ user_id (FK)    │
│ created_at      │   ││ fields (JSON)   │   ││ status          │
└─────────────────┘   ││ enhanced_fields │   ││ created_at      │
                      ││ sample_json     │   ││ updated_at      │
                      ││ document_type   │   ││ file_content    │
                      ││ created_by (FK) │───┘│ file_type       │
                      ││ created_at      │    │ result_data     │
                      ││ version         │    │ error           │
                      │└─────────────────┘    └─────────────────┘
                      │
                      └─────────────────────────────────────────┘
```

### **Schema Design Patterns**

1. **Flexible Field Storage**: JSON columns for dynamic field configurations
2. **BLOB Storage**: Binary document storage for processing
3. **Foreign Key Relationships**: Referential integrity between entities
4. **Audit Trail**: Created/updated timestamps for all entities
5. **Status Tracking**: Processing job lifecycle management

---

## 🔐 Security Architecture

### **Authentication Flow**

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Client    │    │   FastAPI   │    │  Database   │
│  (Browser)  │    │   Server    │    │  (SQLite)   │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       │ 1. Login Request │                  │
       ├─────────────────►│                  │
       │                  │ 2. Validate User │
       │                  ├─────────────────►│
       │                  │ 3. User Data     │
       │                  │◄─────────────────┤
       │                  │ 4. Generate JWT  │
       │                  │                  │
       │ 5. JWT Token     │                  │
       │◄─────────────────┤                  │
       │                  │                  │
       │ 6. API Request   │                  │
       │    + JWT Header  │                  │
       ├─────────────────►│                  │
       │                  │ 7. Verify JWT    │
       │                  │ 8. Extract Claims│
       │                  │ 9. Check Role    │
       │                  │                  │
       │ 10. API Response │                  │
       │◄─────────────────┤                  │
```

### **Role-Based Access Control**

| Role | Permissions | Endpoints |
|------|-------------|-----------|
| **admin** | Full system access | All endpoints |
| **user** | Document processing only | `/api/process/*`, `/api/processing/*`, `/api/user/*` |

---

## 📡 API Design Patterns

### **RESTful Endpoint Structure**

```
Authentication:
POST   /api/login                           # User authentication

Admin Endpoints:
GET    /api/admin/documents                 # List document configs
POST   /api/admin/document/enhanced/configure # Create document config
POST   /api/admin/document/enhanced/configuration/{id}/finalize # Finalize config
DELETE /api/admin/document/{id}             # Delete document config
GET    /api/admin/document/{id}/preview     # Preview document config

User Endpoints:
POST   /api/process/{document_id}           # Process document
GET    /api/processing/{processing_id}/status # Get processing status
GET    /api/user/processing-history         # Get user's processing history
DELETE /api/user/processing-history/clear   # Clear processing history

Utility Endpoints:
GET    /health                              # Health check
GET    /                                    # Serve frontend
```

### **Request/Response Patterns**

All API endpoints follow consistent patterns:

1. **Request Validation**: Pydantic models for input validation
2. **Authentication**: JWT token verification
3. **Authorization**: Role-based access control
4. **Error Handling**: Structured error responses
5. **Response Format**: Consistent JSON structure

---

## 🎨 Frontend Architecture

### **JavaScript Module Structure**

```
static/js/
├── app.js                    # Main application controller
├── auth.js                   # Authentication handling
├── document-config.js        # Document configuration UI
└── enhanced-field-config.js  # Enhanced field management
```

### **Component Responsibilities**

1. **app.js**: Application initialization, routing, global state
2. **auth.js**: Login/logout, token management, role checking
3. **document-config.js**: Document type configuration workflow
4. **enhanced-field-config.js**: Complex field structure management

### **Real-time Updates**

The frontend uses polling for real-time status updates:

```javascript
// Processing status polling
async function pollProcessingStatus(processingId) {
    const interval = setInterval(async () => {
        const status = await fetchProcessingStatus(processingId);
        if (status.status === 'completed' || status.status === 'failed') {
            clearInterval(interval);
            handleProcessingComplete(status);
        }
    }, 2000); // Poll every 2 seconds
}
```

---

## 🔗 Integration Patterns

### **SAP BTP AI Integration**

The system integrates with SAP BTP AI services using:

1. **OAuth 2.0 Authentication**: Client credentials flow
2. **Vision API**: GPT-4 with image analysis capabilities
3. **Function Calling**: Structured data extraction
4. **Error Handling**: Retry logic and fallback mechanisms

### **Webhook Integration**

External systems receive notifications via webhooks:

```json
{
  "event_type": "document_processed",
  "processing_id": "uuid",
  "document_id": "uuid",
  "document_name": "Purchase Requisition",
  "status": "completed",
  "timestamp": "2025-12-10T10:01:30Z",
  "processing_time": "45.2s",
  "extracted_data": {
    // Structured document data
  },
  "metadata": {
    "user_id": "enduser",
    "file_type": "image/png",
    "confidence_score": 0.95
  }
}
```

---

## 📊 Performance Considerations

### **Scalability Patterns**

1. **Async Processing**: Non-blocking document processing
2. **Background Tasks**: FastAPI BackgroundTasks for long-running operations
3. **Database Optimization**: Indexed queries and efficient schema design
4. **Caching**: Token caching for SAP BTP authentication
5. **Resource Management**: Connection pooling and cleanup

### **Performance Metrics**

- **Average Processing Time**: 30-60 seconds per document
- **Concurrent Users**: Supports multiple simultaneous users
- **File Size Limit**: 10MB maximum document size
- **API Response Time**: < 200ms for most endpoints
- **Database Performance**: Optimized queries with proper indexing

---

## 🚀 Deployment Architecture

### **Container Strategy**

```dockerfile
# Multi-stage Docker build
FROM python:3.9-slim as builder
# Install dependencies
FROM python:3.9-slim as runtime
# Copy application and run
```

### **Environment Configuration**

The system supports multiple deployment environments:

- **Development**: Local SQLite, debug logging
- **Staging**: Production-like setup with test data
- **Production**: Optimized configuration, monitoring

---

## 📋 Development Guidelines

### **Code Organization Principles**

1. **Separation of Concerns**: Clear boundaries between layers
2. **Dependency Injection**: Services injected where needed
3. **Error Handling**: Comprehensive error handling at all levels
4. **Testing**: Unit tests for business logic, integration tests for APIs
5. **Documentation**: Inline documentation and type hints

### **Design Patterns Used**

- **Service Layer Pattern**: Business logic encapsulation
- **Repository Pattern**: Data access abstraction
- **Factory Pattern**: Dynamic schema generation
- **Observer Pattern**: Webhook notifications
- **Strategy Pattern**: Different processing strategies

---

## 🔍 Monitoring & Observability

### **Logging Strategy**

```python
# Structured logging throughout the application
import logging

logger = logging.getLogger(__name__)

# Processing events
logger.info(f"Processing started: {processing_id}")
logger.info(f"AI extraction completed: {processing_id}")
logger.error(f"Processing failed: {processing_id}, Error: {error}")
```

### **Health Checks**

The system provides comprehensive health checks:

- **Database Connectivity**: SQLite connection status
- **SAP BTP Integration**: AI service availability
- **Application Status**: Service health indicators

---

## 📚 Related Documentation

For detailed implementation information, see:

- [System Architecture](architecture/system-architecture.md)
- [SAP BTP Integration](integrations/sap-btp-integration.md)
- [AI Processing Pipeline](ai-processing/field-extraction.md)
- [API Design](api-design/endpoint-design.md)
- [Frontend Architecture](frontend/javascript-architecture.md)

---

**Document Maintained By**: OCR Document Processing Team  
**Last Review**: December 2025  
**Next Review**: March 2026
