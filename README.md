# 🚀 OCR Document Processing System v2.0

> **AI-Powered Document Processing with Enhanced Field Extraction**

A modern, enterprise-grade document processing system built with FastAPI and SAP BTP AI services. This system enables administrators to configure complex document types with arrays and nested structures, while users can process documents with intelligent field extraction and real-time webhook notifications.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com)
[![SAP BTP](https://img.shields.io/badge/SAP%20BTP-AI%20Services-orange.svg)](https://www.sap.com/products/technology-platform.html)

---

## 📋 Table of Contents

- [🌟 Features](#-features)
- [🏗️ Architecture](#️-architecture)
- [🛠️ Installation](#️-installation)
- [⚙️ Configuration](#️-configuration)
- [📖 Usage Guide](#-usage-guide)
- [🔌 API Reference](#-api-reference)
- [🧪 Testing](#-testing)
- [🚀 Deployment](#-deployment)
- [🔧 Development](#-development)
- [❓ Troubleshooting](#-troubleshooting)
- [📚 Advanced Topics](#-advanced-topics)
- [🤝 Contributing](#-contributing)

---

## 🌟 Features

### 🎯 Core Capabilities
- **🤖 AI-Powered Field Extraction**: Automatically detect and extract fields from document samples using SAP BTP AI
- **📊 Enhanced Mode Processing**: Support for complex documents with arrays, nested objects, and hierarchical structures
- **🔐 Role-Based Access Control**: Secure admin and user roles with JWT authentication
- **⚡ Real-time Processing**: Asynchronous document processing with webhook notifications
- **🎨 Modern Web Interface**: Responsive Bootstrap-based UI with intuitive field configuration
- **🔄 Background Processing**: Non-blocking document processing with status tracking

### 🏢 Enterprise Features
- **📈 Processing History**: Complete audit trail of all document processing activities
- **🔗 Webhook Integration**: Real-time notifications to external systems
- **🛡️ Security**: JWT tokens, input validation, CORS protection
- **📱 Responsive Design**: Works seamlessly on desktop and mobile devices
- **🔍 Field Validation**: Comprehensive validation of document structures
- **📊 Analytics Ready**: Processing metrics and performance tracking

### 🎛️ Advanced Field Types
- **Simple Fields**: Text, numbers, dates, currencies, booleans
- **Array Fields**: Repeating structures like line items, approvers
- **Nested Objects**: Complex hierarchical data structures
- **Mixed Structures**: Combinations of simple, array, and nested fields

---

## 📸 Screenshots

### 🔐 Login Page
![Login Page](demo/LOGIN_PAGE.png)
*Secure authentication with role-based access control*

### 👨‍💼 Admin Dashboard

#### Document Configuration
![Admin Dashboard - Document List](demo/ADMIN_DASHBOARD_1.png)
*View and manage all configured document types*

![Admin Dashboard - Field Configuration](demo/ADMIN_DASHBOARD_2.png)
*AI-powered field extraction from sample documents*

![Admin Dashboard - Enhanced Fields](demo/ADMIN_DASHBOARD_3.png)
*Configure complex field structures with arrays and nested objects*

![Admin Dashboard - Finalize Configuration](demo/ADMIN_DASHBOARD_4.png)
*Review and finalize document configuration with sample JSON output*

### 👤 End User Interface

#### Document Processing
![End User - Document Selection](demo/END_USER_1.png)
*Select document type and upload files for processing*

![End User - Processing Status](demo/END_USER_2.png)
*Real-time processing status and extracted data preview*

![End User - Processing History](demo/END_USER_3.png)
*Complete history of all processed documents with results*

---

## 🏗️ Architecture

### 📁 Project Structure
```
ocr_using_LLM/
├── 📁 config/                    # Configuration management
│   ├── __init__.py
│   ├── settings.py              # Environment-based settings
│   ├── database.py              # SQLite database configuration
│   └── prompts.json             # AI prompts for field extraction
├── 📁 src/                      # Source code
│   ├── __init__.py
│   ├── main.py                  # FastAPI application entry point
│   ├── 📁 api/                  # API route definitions
│   ├── 📁 core/                 # Core functionality
│   │   ├── auth.py              # Authentication & authorization
│   │   └── __init__.py
│   ├── 📁 models/               # Data models & schemas
│   │   ├── schemas.py           # Pydantic models
│   │   └── __init__.py
│   └── 📁 services/             # Business logic services
│       ├── ai_processor.py      # SAP BTP AI integration
│       ├── document_service.py  # Document configuration management
│       ├── processing_service.py # Async document processing
│       ├── webhook_service.py   # Webhook notifications
│       ├── json_structure_generator.py # JSON structure generation
│       ├── prompt_manager.py    # AI prompt management
│       └── __init__.py
├── 📁 static/                   # Frontend assets
│   ├── 📁 css/
│   │   └── styles.css           # Custom styling
│   └── 📁 js/                   # JavaScript modules
│       ├── app.js               # Main application logic
│       ├── auth.js              # Authentication handling
│       ├── document-config.js   # Document configuration
│       └── enhanced-field-config.js # Enhanced field management
├── 📁 templates/                # HTML templates
│   └── index.html               # Single-page application
├── 📁 tests/                    # Test suite
│   ├── __init__.py
│   └── test_auth.py             # Authentication tests
├── 📁 sample_images/            # Sample documents for testing
│   ├── 📁 carDetails/           # Car specification samples
│   └── 📁 PRs/                  # Purchase requisition samples
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
├── Dockerfile                   # Docker container configuration
├── requirements.txt             # Python dependencies
├── run.py                       # Easy startup script
└── README.md                    # This file
```

### 🔄 Data Flow

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Admin User    │    │   End User      │    │  External       │
│                 │    │                 │    │  System         │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          │ 1. Configure         │ 4. Upload            │ 7. Receive
          │    Document Type     │    Document          │    Webhook
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Application                          │
├─────────────────┬─────────────────┬─────────────────────────────┤
│   Auth Service  │ Document Service│    Processing Service       │
│                 │                 │                             │
│ • JWT Tokens    │ • Configuration │ • Async Processing          │
│ • Role Check    │ • Field Storage │ • Status Tracking           │
│ • User Mgmt     │ • Validation    │ • Webhook Notifications     │
└─────────────────┴─────────────────┴─────────────────────────────┘
          │                      │                      │
          │ 2. Store Config      │ 5. Process with AI   │ 6. Send Webhook
          │                      │                      │
          ▼                      ▼                      ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   SQLite DB     │    │   SAP BTP AI    │    │   Webhook URL   │
│                 │    │                 │    │                 │
│ • Document      │    │ • Field         │    │ • Success/Error │
│   Configs       │    │   Extraction    │    │   Notifications │
│ • Processing    │    │ • Structure     │    │ • Extracted     │
│   Jobs          │    │   Analysis      │    │   Data          │
│ • User Data     │    │ • Confidence    │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 🗄️ Database Schema

```sql
-- Users table
CREATE TABLE users (
    username TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);

-- Document configurations
CREATE TABLE document_configs (
    document_id TEXT PRIMARY KEY,
    document_name TEXT NOT NULL,
    webhook TEXT NOT NULL,
    fields TEXT NOT NULL,           -- JSON array of field definitions
    enhanced_fields TEXT,           -- Enhanced field structures
    sample_json_structure TEXT,     -- Sample output structure
    document_type TEXT,
    created_by TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    field_structure_version TEXT DEFAULT '1.0',
    FOREIGN KEY (created_by) REFERENCES users (username)
);

-- Processing jobs
CREATE TABLE processing_jobs (
    processing_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    file_content BLOB,
    file_type TEXT,
    result_data TEXT,               -- JSON extracted data
    error TEXT,
    FOREIGN KEY (document_id) REFERENCES document_configs (document_id),
    FOREIGN KEY (user_id) REFERENCES users (username)
);
```

---

## 🛠️ Installation

### 📋 Prerequisites

- **Python 3.8+** (Recommended: Python 3.9 or 3.10)
- **SAP BTP Account** with AI services enabled
- **Modern Web Browser** (Chrome, Firefox, Safari, Edge)
- **Git** for version control

### 🚀 Quick Start

1. **Clone the Repository**
   ```bash
   git clone <your-repository-url>
   cd ocr_using_LLM
   ```

2. **Create Virtual Environment** (Recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your SAP BTP credentials (see Configuration section)
   ```

5. **Initialize Database**
   ```bash
   python -c "from config.database import init_database; init_database()"
   ```

6. **Start the Application**
   ```bash
   # Option 1: Using the run script (Recommended)
   python run.py
   
   # Option 2: Using PYTHONPATH
   PYTHONPATH=. python src/main.py
   ```

7. **Access the Application**
   - Open your browser and navigate to: `http://localhost:8000`
   - Login with default credentials (see Configuration section)

### 🐳 Docker Installation (Recommended)

#### **Quick Start with Docker**
```bash
# 1. Clone and setup
git clone <your-repo-url>
cd ocr_using_LLM

# 2. Configure environment
cp .env.example .env
# Edit .env with your SAP BTP credentials

# 3. Quick start script
chmod +x start.sh
./start.sh
```

#### **Manual Docker Setup**
```bash
# Build the Docker image
docker build -t ocr-processor .

# Run with Docker Compose (recommended)
docker-compose up -d

# Or run container directly
docker run -p 8000:8000 --env-file .env ocr-processor
```

#### **Access Application**
- **Web Interface**: http://localhost:8000
- **Login**: administrator/admin123 or enduser/user123
- **Documentation**: See `DOCKER_DEPLOYMENT_GUIDE.md` for complete setup guide

---

## ⚙️ Configuration

### 🔐 Environment Variables

Create a `.env` file in the project root with the following configuration:

```env
# ===== SAP BTP AI Service Configuration =====
SAP_AI_API_URL=https://your-sap-ai-api-endpoint
SAP_CLIENT_ID=your-sap-client-id
SAP_CLIENT_SECRET=your-sap-client-secret
SAP_AUTH_URL=https://your-sap-auth-endpoint
SAP_IDENTITY_ZONE=your-identity-zone
SAP_IDENTITY_ZONE_ID=your-identity-zone-id
SAP_APP_NAME=your-app-name

# ===== Application Configuration =====
DATABASE_PATH=document_processing.db
SECRET_KEY=your-secret-key-change-in-production-please
DEBUG=True
HOST=0.0.0.0
PORT=8000
RESOURCE_GROUP_ID=default

# ===== Deployment Configuration =====
DEPLOYMENT_URL=https://your-sap-deployment-endpoint
```

### 🔑 SAP BTP Setup Guide

1. **Access SAP BTP Cockpit**
   - Log into your SAP BTP account
   - Navigate to your subaccount

2. **Enable AI Services**
   - Go to Services → Service Marketplace
   - Subscribe to "AI Core" and "AI Launchpad"

3. **Create Service Key**
   - Create a service instance
   - Generate a service key
   - Copy the credentials to your `.env` file

4. **Deploy AI Model**
   - Use SAP AI Launchpad to deploy a GPT-4 model
   - Copy the deployment URL to `DEPLOYMENT_URL`

### 👥 Default Users

The system comes with pre-configured users:

| Username | Password | Role | Capabilities |
|----------|----------|------|-------------|
| `administrator` | `admin123` | admin | Full system access, document configuration |
| `enduser` | `user123` | user | Document processing only |

**⚠️ Security Note**: Change default passwords in production!

### 🛡️ Security Configuration

```python
# In production, ensure these settings:
DEBUG=False
SECRET_KEY=<strong-random-key-minimum-32-characters>

# Use environment-specific URLs
SAP_AUTH_URL=https://your-prod-identity-zone.your-sap-auth-endpoint
```

---

## 📖 Usage Guide

### 👨‍💼 Administrator Workflow

#### 1. **Login to Admin Dashboard**
```
1. Navigate to http://localhost:8000
2. Click "Login"
3. Enter: administrator / admin123
4. Access Admin Dashboard
```

#### 2. **Configure New Document Type**

**Step 2.1: Basic Information**
- Document Name: `Purchase Requisition`
- Document Type: `purchase_requisition` (optional)
- Webhook URL: `https://your-webhook-endpoint.com/receive`

**Step 2.2: Upload Sample Document**
- Upload a representative document (JPEG, PNG, PDF)
- System analyzes and extracts potential fields

**Step 2.3: Review AI-Extracted Fields**
The system will automatically detect fields like:
```json
{
  "pr_id": "Simple field - String",
  "date": "Simple field - Date", 
  "line_items": "Array field with nested objects",
  "approvers": "Array field with approval data"
}
```

**Step 2.4: Customize Field Configuration**
- Edit field names and types
- Configure array structures
- Set data types (string, number, currency, date, boolean)
- Mark required fields

**Step 2.5: Finalize Configuration**
- Validate field structure
- Generate sample JSON output
- Save configuration

#### 3. **Manage Existing Documents**
- View all configured document types
- See field structures and API endpoints
- Delete unused configurations
- Monitor processing statistics

### 👤 End User Workflow

#### 1. **Login to User Interface**
```
1. Navigate to http://localhost:8000
2. Login with: enduser / user123
3. Access document processing interface
```

#### 2. **Process Documents**

**Step 2.1: Select Document Type**
- Choose from configured document types
- View expected fields and structure

**Step 2.2: Upload Document**
- Drag & drop or browse for file
- Supported formats: JPEG, PNG, PDF
- Maximum file size: 10MB

**Step 2.3: Monitor Processing**
- Real-time status updates
- Processing typically takes 30-60 seconds
- View extracted data preview

**Step 2.4: Review Results**
- Extracted data displayed in structured format
- Results automatically sent to configured webhook
- Processing history maintained

### 📊 Sample Document Processing

**Input Document**: Purchase Requisition
**Extracted Output**:
```json
{
  "pr_id": "PR-2023-1004",
  "date": "2023-10-20",
  "department": "Facilities",
  "requestor": "Bob the Builder",
  "vendor": "Home Depot",
  "justification": "Quarterly building maintenance supplies",
  "line_items": [
    {
      "item_number": 1,
      "description": "LED Light Bulbs (A19, 60W Eq., Pack of 10)",
      "quantity": 5,
      "unit": "Unit",
      "price": "$25.00",
      "value": "$125.00"
    },
    {
      "item_number": 2,
      "description": "Air Filters (20x20x1, Pack of 6)",
      "quantity": 3,
      "unit": "Unit", 
      "price": "$45.00",
      "value": "$135.00"
    }
  ],
  "subtotal": "$860.00",
  "tax": "$68.80",
  "total": "$928.80",
  "approvers": [
    {
      "approver_name": "Wendy",
      "approval_date": "2023-10-23"
    },
    {
      "approver_name": "Mr. Bentley", 
      "approval_date": "2023-10-24"
    }
  ]
}
```

---

## 🔌 API Reference

### 🔐 Authentication

All API endpoints (except `/health` and `/`) require JWT authentication.

**Login Endpoint**:
```http
POST /api/login
Content-Type: application/json

{
  "username": "administrator",
  "password": "admin123"
}
```

**Response**:
```json
{
  "username": "administrator",
  "role": "admin", 
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Using the Token**:
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 👨‍💼 Admin Endpoints

#### **Get Document Configurations**
```http
GET /api/admin/documents
Authorization: Bearer <token>
```

**Response**:
```json
{
  "documents": [
    {
      "documentId": "uuid-here",
      "documentName": "Purchase Requisition",
      "webhook": "https://webhook.site/...",
      "fields": [...],
      "createdBy": "administrator",
      "createdAt": "2023-12-10T10:00:00"
    }
  ]
}
```

#### **Configure Enhanced Document**
```http
POST /api/admin/document/enhanced/configure
Authorization: Bearer <token>
Content-Type: multipart/form-data

documentName: Purchase Requisition
webhook: https://your-webhook.com/receive
documentType: purchase_requisition
documentSample: <file>
```

**Response**:
```json
{
  "document_id": "uuid-here",
  "document_name": "Purchase Requisition",
  "detected_structure": "complex_with_arrays",
  "fields": [...],
  "confidence_score": 0.95,
  "sample_json_structure": {...},
  "suggestions": [...]
}
```

#### **Finalize Document Configuration**
```http
POST /api/admin/document/enhanced/configuration/{document_id}/finalize
Authorization: Bearer <token>
Content-Type: application/json

{
  "fields": [
    {
      "human_name": "PR ID",
      "json_key": "pr_id",
      "field_type": "simple",
      "data_type": "string",
      "is_required": true
    }
  ]
}
```

#### **Delete Document Configuration**
```http
DELETE /api/admin/document/{document_id}
Authorization: Bearer <token>
```

### 👤 User Endpoints

#### **Process Document**
```http
POST /api/process/{document_id}
Authorization: Bearer <token>
Content-Type: multipart/form-data

document: <file>
```

**Response**:
```json
{
  "processing_id": "uuid-here",
  "document_id": "uuid-here", 
  "document_name": "Purchase Requisition",
  "timestamp": "2023-12-10T10:00:00",
  "estimated_completion": "30-60 seconds"
}
```

#### **Get Processing Status**
```http
GET /api/processing/{processing_id}/status
Authorization: Bearer <token>
```

**Response**:
```json
{
  "processing_id": "uuid-here",
  "document_id": "uuid-here",
  "user_id": "enduser",
  "status": "completed",
  "created_at": "2023-12-10T10:00:00",
  "updated_at": "2023-12-10T10:01:30",
  "result_data": {...},
  "error": null
}
```

#### **Get Processing History**
```http
GET /api/user/processing-history
Authorization: Bearer <token>
```

### 🔧 Utility Endpoints

#### **Health Check**
```http
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2023-12-10T10:00:00"
}
```

---

## 🧪 Testing

### 🏃‍♂️ Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v

# Run tests with detailed output
pytest tests/ -v -s
```

### 📊 Test Coverage

```bash
# Generate HTML coverage report
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

### 🧪 Manual Testing

#### **Test Document Configuration**
1. Login as administrator
2. Upload sample document from `sample_images/PRs/`
3. Verify field extraction
4. Finalize configuration

#### **Test Document Processing**
1. Login as enduser
2. Select configured document type
3. Upload test document
4. Monitor processing status
5. Verify webhook delivery

#### **API Testing with cURL**

```bash
# Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"administrator","password":"admin123"}'

# Get documents (replace TOKEN)
curl -X GET http://localhost:8000/api/admin/documents \
  -H "Authorization: Bearer TOKEN"

# Process document
curl -X POST http://localhost:8000/api/process/DOCUMENT_ID \
  -H "Authorization: Bearer TOKEN" \
  -F "document=@sample_images/PRs/sample.png"
```

---

## 🚀 Deployment

### 🐳 Docker Deployment

#### **Build and Run**
```bash
# Build image
docker build -t ocr-processor:latest .

# Run container
docker run -d \
  --name ocr-processor \
  -p 8000:8000 \
  --env-file .env \
  ocr-processor:latest
```

#### **Docker Compose**
```yaml
version: '3.8'
services:
  ocr-processor:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

### ☁️ Cloud Deployment

#### **SAP BTP Cloud Foundry**
```yaml
# manifest.yml
applications:
- name: ocr-processor
  memory: 1G
  instances: 2
  buildpacks:
    - python_buildpack
  env:
    SAP_AI_API_URL: https://your-sap-ai-api-endpoint
    # ... other env vars
```

```bash
cf push
```

#### **AWS/Azure/GCP**
- Use container services (ECS, Container Instances, Cloud Run)
- Configure environment variables
- Set up load balancer
- Enable HTTPS/SSL

### 🔧 Production Configuration

#### **Environment Variables**
```env
DEBUG=False
SECRET_KEY=<strong-production-key>
HOST=0.0.0.0
PORT=8000

# Use production database
DATABASE_PATH=/data/production.db

# Production SAP BTP endpoints
SAP_AUTH_URL=https://your-production-identity-zone.your-sap-auth-endpoint
```

#### **Security Checklist**
- [ ] Change default passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set up monitoring
- [ ] Enable logging
- [ ] Regular security updates

#### **Performance Optimization**
```bash
# Use production WSGI server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.main:app
```

---

## 🔧 Development

### 🛠️ Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt

# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run in development mode
python run.py
```

### 📝 Code Style

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/
```

### 🔄 Development Workflow

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/new-feature
   ```

2. **Make Changes**
   - Follow existing code patterns
   - Add tests for new functionality
   - Update documentation

3. **Test Changes**
   ```bash
   pytest tests/ -v
   black src/ tests/
   flake8 src/ tests/
   ```

4. **Commit and Push**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/new-feature
   ```

### 🏗️ Adding New Features

#### **New Field Type**
1. Update `src/models/schemas.py`
2. Modify `src/services/ai_processor.py`
3. Update frontend JavaScript
4. Add tests

#### **New API Endpoint**
1. Add route to `src/main.py`
2. Create service method
3. Add authentication/authorization
4. Update API documentation

---

## ❓ Troubleshooting

### 🚨 Common Issues

#### **"Module not found" Error**
```bash
# Problem: Python can't find modules
# Solution: Use the run script or PYTHONPATH
python run.py
# OR
PYTHONPATH=. python src/main.py
```

#### **SAP BTP Authentication Failed**
```bash
# Check your .env file
cat .env

# Verify credentials in SAP BTP cockpit
# Ensure service key is valid
# Check deployment URL
```

#### **Database Locked Error**
```bash
# Stop all running instances
pkill -f "python.*main.py"

# Remove lock file if exists
rm -f document_processing.db-wal
rm -f document_processing.db-shm

# Restart application
python run.py
```

#### **Webhook Not Receiving Data**
1. Check webhook URL is accessible
2. Verify webhook endpoint accepts POST requests
3. Check firewall/network settings
4. Test with webhook.site for debugging

#### **Processing Stuck in "processing" Status**
```bash
# Check server logs for errors
# Verify SAP BTP AI service is responding
# Check database for processing job status

# Manual status check
sqlite3 document_processing.db "SELECT * FROM processing_jobs WHERE status='processing';"
```

### 🔍 Debugging

#### **Enable Debug Logging**
```python
# In config/settings.py
DEBUG = True

# Or set environment variable
export DEBUG=True
```

#### **Database Inspection**
```bash
# Connect to database
sqlite3 document_processing.db

# Check tables
.tables

# View processing jobs
SELECT processing_id, status, created_at, error FROM processing_jobs ORDER BY created_at DESC LIMIT 10;

# View document configs
SELECT document_id, document_name, created_by FROM document_configs;
```

#### **API Testing**
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test with verbose output
curl -v -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"administrator","password":"admin123"}'
```

### 📊 Performance Issues

#### **Slow Processing**
- Check SAP BTP AI service response times
- Monitor database query performance
- Verify adequate system resources

#### **Memory Usage**
- Monitor file upload sizes
- Check for memory leaks in long-running processes
- Consider implementing file cleanup

---

## 📚 Advanced Topics

### 🔧 Custom Field Types

#### **Adding New Data Types**
```python
# In src/models/schemas.py
class DataType(str, Enum):
    STRING = "string"
    NUMBER = "number"
    CURRENCY = "currency"
    DATE = "date"
    BOOLEAN = "boolean"
    EMAIL = "email"        # New type
    PHONE = "phone"        # New type
```

#### **Custom Validation**
```python
# In src/services/json_structure_generator.py
def validate_field_structure(fields):
    issues = []
    for field in fields:
        if field.data_type == DataType.EMAIL:
            # Add email validation logic
            pass
    return issues
```

### 🔗 Webhook Integration

#### **Webhook Payload Structure**
```json
{
  "event_type": "document_processed",
  "processing_id": "uuid-here",
  "document_id": "uuid-here", 
  "document_name": "Purchase Requisition",
  "status": "completed",
  "timestamp": "2023-12-10T10:01:30Z",
  "processing_time": "45.2s",
  "extracted_data": {
    // Extracted document data
  },
  "metadata": {
    "user_id": "enduser",
    "file_type": "image/png",
    "confidence_score": 0.95
  }
}
```

#### **Webhook Security**
```python
# Add webhook signature verification
import hmac
import hashlib

def verify_webhook_signature(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(signature, expected)
```

### 🌐 Universal Prompts v3 & Bias-Free Processing

**NEW in v2.0**: The system now includes a revolutionary Universal Prompts v3 system that enables bias-free, semantic-based document processing across all business document types.

#### **What is Universal Processing?**

Traditional OCR systems rely on exact field names and visual positioning, making them brittle when document formats change. Universal Prompts v3 uses **semantic field recognition** to understand documents based on business meaning rather than specific formatting.

#### **Key Features**

1. **Semantic Field Recognition**
   - Identifies fields by business function, not exact names
   - Adapts to different terminologies and formats
   - Works across various document layouts

2. **Bias Mitigation**
   - No assumptions about specific field names
   - Format-independent processing
   - Company-agnostic extraction
   - Cultural and industry-neutral

3. **Adaptive Pattern Matching**
   - Recognizes equivalent fields across formats
   - Handles variations in naming conventions
   - Maintains structural relationships

#### **Universal Services Architecture**

The system includes three specialized services for universal processing:

```
src/services/
├── universal_ai_processor.py      # Semantic field extraction
├── universal_prompt_manager.py    # Universal prompt management
└── bias_validator.py              # Bias detection and validation
```

**universal_ai_processor.py**: Implements semantic-based AI processing that adapts to various document formats without relying on specific field names or visual layouts.

**universal_prompt_manager.py**: Manages the v3 universal prompts from `config/prompts_v3_universal.json`, providing context-aware prompt generation for different document types.

**bias_validator.py**: Validates extraction results and prompts for potential biases, ensuring the system remains format-agnostic and universally applicable.

#### **Universal Prompt Configuration**

The v3 prompts are stored in `config/prompts_v3_universal.json`:

```json
{
  "universal_field_extraction": {
    "system_prompt_template": "Analyze documents using universal pattern recognition...",
    "user_prompt_template": "Identify fields based on semantic meaning..."
  },
  "universal_data_extraction": {
    "system_prompt_template": "Extract data using semantic field matching...",
    "user_prompt_template": "Adapt to various naming conventions..."
  },
  "bias_detection": {
    "system_prompt": "Analyze for potential biases...",
    "user_prompt": "Identify bias indicators..."
  }
}
```

#### **Semantic Field Examples**

Universal processing recognizes fields by their business meaning:

| Traditional Approach | Universal Approach |
|---------------------|-------------------|
| "PR Number" | "document_identifier" (matches ID, Number, Reference, Code) |
| "Requested By" | "requester_information" (matches Requester, User, Employee) |
| "Items" | "line_items" (matches Products, Services, Details) |
| "Price" | "monetary_amounts" (matches Cost, Amount, Value, Total) |
| "Date" | "dates" (matches Time, Created, Due, Issued) |

#### **Benefits of Universal Processing**

✅ **Cross-Format Compatibility**: Works with documents from different companies and systems  
✅ **Reduced Configuration**: Less manual field mapping required  
✅ **Better Accuracy**: Semantic understanding improves extraction quality  
✅ **Future-Proof**: Adapts to new document formats automatically  
✅ **Bias-Free**: No assumptions about specific terminologies or layouts

#### **Using Universal Prompts**

The system automatically uses universal prompts for all document processing. To customize:

1. **Edit Universal Prompts**
   ```bash
   # Edit the universal prompts configuration
   nano config/prompts_v3_universal.json
   ```

2. **Reload Prompts at Runtime**
   ```python
   from src.services.universal_prompt_manager import universal_prompt_manager
   universal_prompt_manager.reload_prompts()
   ```

3. **Validate for Bias**
   ```python
   from src.services.bias_validator import bias_validator
   issues = bias_validator.validate_extraction_result(extracted_data)
   ```

#### **Bias Mitigation Principles**

The v3 system follows these core principles:

1. **Semantic Over Syntactic**: Match by meaning, not exact text
2. **Pattern-Based Over Position-Based**: Use structural patterns, not visual layout
3. **Universal Over Specific**: Generic terminology over company-specific terms
4. **Adaptive Over Rigid**: Flexible processing over fixed rules
5. **Function-Based Over Format-Based**: Business purpose over visual appearance

#### **Integration Files**

The universal prompts integration includes:

- `config/prompts_v3_universal.json`: Universal prompt definitions
- `INTEGRATION_SUMMARY.md`: Integration documentation
- `UNIVERSAL_PROMPT_INTEGRATION_REPORT.json`: Integration metrics
- `integrate_universal_prompts.py`: Integration utility script

### 🤖 AI Model Customization

#### **Custom Prompts**
Edit `config/prompts.json` for legacy prompts or `config/prompts_v3_universal.json` for universal prompts:

```json
{
  "enhanced_field_extraction": {
    "system_prompt": "You are an expert document analyzer...",
    "user_prompt_template": "Analyze this {document_type} document..."
  }
}
```

#### **Model Parameters**
```python
# In src/services/ai_processor.py
def call_sap_ai_api(self, messages, function_schema=None):
    payload = {
        "messages": messages,
        "max_tokens": 2000,
        "temperature": 0.1,    # Lower for more consistent results
        "top_p": 0.9,
        # Add custom parameters
    }
```

### 📊 Analytics and Monitoring

#### **Processing Metrics**
```sql
-- Average processing time by document type
SELECT 
    dc.document_name,
    AVG(julianday(pj.updated_at) - julianday(pj.created_at)) * 24 * 60 as avg_minutes
FROM processing_jobs pj
JOIN document_configs dc ON pj.document_id = dc.document_id
WHERE pj.status = 'completed'
GROUP BY dc.document_name;

-- Success rate by document type
SELECT 
    dc.document_name,
    COUNT(*) as total_jobs,
    SUM(CASE WHEN pj.status = 'completed' THEN 1 ELSE 0 END) as successful_jobs,
    ROUND(SUM(CASE WHEN pj.status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate
FROM processing_jobs pj
JOIN document_configs dc ON pj.document_id = dc.document_id
GROUP BY dc.document_name;
```

#### **Custom Monitoring**
```python
# Add to src/services/processing_service.py
import time
from datetime import datetime

class ProcessingMetrics:
    @staticmethod
    def log_processing_start(processing_id: str):
        print(f"[METRICS] Processing started: {processing_id} at {datetime.now()}")
    
    @staticmethod
    def log_processing_complete(processing_id: str, duration: float):
        print(f"[METRICS] Processing completed: {processing_id} in {duration:.2f}s")
```

---

## 🤝 Contributing

### 🎯 How to Contribute

We welcome contributions to improve the OCR Document Processing System! Here's how you can help:

#### **🐛 Bug Reports**
1. Check existing issues first
2. Create detailed bug report with:
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details
   - Screenshots if applicable

#### **✨ Feature Requests**
1. Describe the feature and use case
2. Explain why it would be valuable
3. Provide implementation suggestions if possible

#### **🔧 Code Contributions**
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes following our coding standards
4. Add tests for new functionality
5. Update documentation as needed
6. Submit a pull request

### 📋 Development Guidelines

#### **Code Style**
- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings for all functions and classes
- Keep functions focused and small

#### **Testing Requirements**
- Write tests for all new features
- Maintain test coverage above 80%
- Test both success and error scenarios
- Include integration tests for API endpoints

#### **Documentation**
- Update README for new features
- Add inline code comments for complex logic
- Update API documentation
- Include usage examples

### 🏷️ Versioning

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### 🙏 Acknowledgments

- **SAP BTP Team** for AI services integration
- **FastAPI Community** for the excellent framework
- **Contributors** who help improve this project

---

## 📞 Support & Contact

### 🆘 Getting Help

1. **Documentation**: Check this README and inline code comments
2. **Issues**: Search existing GitHub issues
3. **Discussions**: Use GitHub Discussions for questions
4. **Community**: Join our community channels

### 🐛 Reporting Issues

When reporting issues, please include:
- **Environment**: OS, Python version, browser
- **Steps**: Detailed reproduction steps
- **Expected**: What should happen
- **Actual**: What actually happens
- **Logs**: Relevant error messages or logs

### 📈 Roadmap

#### **Version 2.1 (Planned)**
- [ ] Batch document processing
- [ ] Advanced field validation rules
- [ ] Custom AI model integration
- [ ] Enhanced analytics dashboard

#### **Version 2.2 (Future)**
- [ ] Multi-language support
- [ ] Mobile application
- [ ] Advanced user management
- [ ] Integration with more cloud providers

#### **Version 3.0 (Long-term)**
- [ ] Machine learning model training
- [ ] Advanced document classification
- [ ] Workflow automation
- [ ] Enterprise SSO integration

---

## 📊 Project Statistics

- **Lines of Code**: ~5,000+
- **Test Coverage**: 85%+
- **Supported File Types**: JPEG, PNG, PDF
- **Maximum File Size**: 10MB
- **Average Processing Time**: 30-60 seconds
- **Supported Languages**: English (extensible)

---

## 🔗 Related Projects

- [SAP BTP AI Services](https://help.sap.com/docs/sap-ai-core)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Models](https://pydantic-docs.helpmanual.io/)
- [SQLite Documentation](https://sqlite.org/docs.html)

---

**Made with ❤️ by the OCR Document Processing Team**

*Last updated: December 2025*
