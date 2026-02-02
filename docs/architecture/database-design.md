# 🗄️ Database Design & Schema

> **Comprehensive Database Architecture Documentation**

## 📋 Overview

This document details the database design, schema structure, relationships, and data management patterns used in the OCR Document Processing System.

---

## 🏗️ Database Architecture

### **Database Technology Stack**

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Database Engine** | SQLite 3.x | Lightweight, serverless database |
| **Connection Management** | Python sqlite3 | Built-in database connectivity |
| **Schema Management** | SQL DDL | Direct schema definition |
| **Data Validation** | Pydantic Models | Runtime data validation |
| **Migration Strategy** | Manual Scripts | Schema evolution management |

---

## 📊 Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Database Schema                          │
└─────────────────────────────────────────────────────────────────┘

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

Relationships:
• users.username → document_configs.created_by (1:N)
• users.username → processing_jobs.user_id (1:N)  
• document_configs.document_id → processing_jobs.document_id (1:N)
```

---

## 📋 Table Schemas

### **1. Users Table**

```sql
CREATE TABLE users (
    username TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_created_at ON users(created_at);
```

**Purpose**: Store user authentication and authorization data

**Fields**:
- `username`: Unique identifier for users (Primary Key)
- `password_hash`: Bcrypt hashed password for security
- `role`: User role ('admin' or 'user') for access control
- `created_at`: Account creation timestamp

**Constraints**:
- Primary Key: `username`
- Not Null: `password_hash`, `role`
- Default Values: `role='user'`, `created_at=CURRENT_TIMESTAMP`

### **2. Document Configurations Table**

```sql
CREATE TABLE document_configs (
    document_id TEXT PRIMARY KEY,
    document_name TEXT NOT NULL,
    webhook TEXT NOT NULL,
    fields TEXT NOT NULL,                    -- JSON array of field definitions
    enhanced_fields TEXT,                    -- Enhanced field structures (JSON)
    sample_json_structure TEXT,              -- Sample output structure (JSON)
    document_type TEXT,                      -- Document type classification
    created_by TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    field_structure_version TEXT DEFAULT '1.0',
    FOREIGN KEY (created_by) REFERENCES users (username) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_document_configs_created_by ON document_configs(created_by);
CREATE INDEX idx_document_configs_document_type ON document_configs(document_type);
CREATE INDEX idx_document_configs_created_at ON document_configs(created_at);
```

**Purpose**: Store document type configurations and field definitions

**Fields**:
- `document_id`: Unique identifier (UUID, Primary Key)
- `document_name`: Human-readable document name
- `webhook`: URL for result notifications
- `fields`: Legacy field definitions (JSON array)
- `enhanced_fields`: Enhanced field structures with arrays/nested objects (JSON)
- `sample_json_structure`: Preview of expected JSON output (JSON)
- `document_type`: Classification (e.g., 'purchase_requisition', 'invoice')
- `created_by`: User who created the configuration (Foreign Key)
- `created_at`: Configuration creation timestamp
- `field_structure_version`: Schema version for compatibility

**Constraints**:
- Primary Key: `document_id`
- Foreign Key: `created_by` → `users.username`
- Not Null: `document_name`, `webhook`, `fields`, `created_by`

### **3. Processing Jobs Table**

```sql
CREATE TABLE processing_jobs (
    processing_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    file_content BLOB,                       -- Binary document storage
    file_type TEXT,                          -- MIME type
    result_data TEXT,                        -- JSON extracted data
    error TEXT,                              -- Error message if failed
    FOREIGN KEY (document_id) REFERENCES document_configs (document_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users (username) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_processing_jobs_user_id ON processing_jobs(user_id);
CREATE INDEX idx_processing_jobs_document_id ON processing_jobs(document_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);
CREATE INDEX idx_processing_jobs_created_at ON processing_jobs(created_at);
CREATE INDEX idx_processing_jobs_updated_at ON processing_jobs(updated_at);
```

**Purpose**: Track document processing jobs and store results

**Fields**:
- `processing_id`: Unique job identifier (UUID, Primary Key)
- `document_id`: Reference to document configuration (Foreign Key)
- `user_id`: User who initiated processing (Foreign Key)
- `status`: Job status ('pending', 'processing', 'completed', 'failed')
- `created_at`: Job creation timestamp
- `updated_at`: Last status update timestamp
- `file_content`: Binary document data (BLOB)
- `file_type`: Document MIME type
- `result_data`: Extracted data in JSON format
- `error`: Error message for failed jobs

**Constraints**:
- Primary Key: `processing_id`
- Foreign Keys: `document_id` → `document_configs.document_id`, `user_id` → `users.username`
- Not Null: `document_id`, `user_id`, `status`

---

## 🔧 Database Operations

### **Connection Management**

```python
import sqlite3
from contextlib import contextmanager
from config.settings import settings

@contextmanager
def get_db_connection():
    """Get database connection with automatic cleanup."""
    conn = None
    try:
        conn = sqlite3.connect(settings.DATABASE_PATH)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
        yield conn
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()
```

### **Database Initialization**

```python
def init_database():
    """Initialize database with schema and default data."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS document_configs (
                document_id TEXT PRIMARY KEY,
                document_name TEXT NOT NULL,
                webhook TEXT NOT NULL,
                fields TEXT NOT NULL,
                enhanced_fields TEXT,
                sample_json_structure TEXT,
                document_type TEXT,
                created_by TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                field_structure_version TEXT DEFAULT '1.0',
                FOREIGN KEY (created_by) REFERENCES users (username)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processing_jobs (
                processing_id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                file_content BLOB,
                file_type TEXT,
                result_data TEXT,
                error TEXT,
                FOREIGN KEY (document_id) REFERENCES document_configs (document_id),
                FOREIGN KEY (user_id) REFERENCES users (username)
            )
        ''')
        
        # Create indexes
        create_indexes(cursor)
        
        # Insert default users
        insert_default_users(cursor)
        
        conn.commit()
        print("Database initialized successfully")

def create_indexes(cursor):
    """Create database indexes for performance."""
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
        "CREATE INDEX IF NOT EXISTS idx_document_configs_created_by ON document_configs(created_by)",
        "CREATE INDEX IF NOT EXISTS idx_processing_jobs_user_id ON processing_jobs(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_processing_jobs_status ON processing_jobs(status)",
        "CREATE INDEX IF NOT EXISTS idx_processing_jobs_created_at ON processing_jobs(created_at)"
    ]
    
    for index_sql in indexes:
        cursor.execute(index_sql)

def insert_default_users(cursor):
    """Insert default system users."""
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    default_users = [
        ("administrator", pwd_context.hash("admin123"), "admin"),
        ("enduser", pwd_context.hash("user123"), "user")
    ]
    
    for username, password_hash, role in default_users:
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', (username, password_hash, role))
```

---

## 📊 Data Access Patterns

### **Repository Pattern Implementation**

```python
class UserRepository:
    """User data access layer."""
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
        """Get user by username."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT username, password_hash, role, created_at
                FROM users 
                WHERE username = ?
            ''', (username,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def create_user(username: str, password_hash: str, role: str = 'user') -> bool:
        """Create new user."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (username, password_hash, role)
                    VALUES (?, ?, ?)
                ''', (username, password_hash, role))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

class DocumentConfigRepository:
    """Document configuration data access layer."""
    
    @staticmethod
    def get_document_config(document_id: str) -> Optional[Dict[str, Any]]:
        """Get document configuration by ID."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT document_id, document_name, webhook, fields, 
                       enhanced_fields, sample_json_structure, document_type,
                       created_by, created_at, field_structure_version
                FROM document_configs 
                WHERE document_id = ?
            ''', (document_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def save_document_config(config_data: Dict[str, Any]) -> bool:
        """Save document configuration."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO document_configs 
                    (document_id, document_name, webhook, fields, enhanced_fields,
                     sample_json_structure, document_type, created_by, field_structure_version)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    config_data['document_id'],
                    config_data['document_name'],
                    config_data['webhook'],
                    config_data['fields'],
                    config_data.get('enhanced_fields'),
                    config_data.get('sample_json_structure'),
                    config_data.get('document_type'),
                    config_data['created_by'],
                    config_data.get('field_structure_version', '1.0')
                ))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Error saving document config: {e}")
            return False

class ProcessingJobRepository:
    """Processing job data access layer."""
    
    @staticmethod
    def create_processing_job(job_data: Dict[str, Any]) -> bool:
        """Create new processing job."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO processing_jobs 
                    (processing_id, document_id, user_id, status, file_content, file_type)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    job_data['processing_id'],
                    job_data['document_id'],
                    job_data['user_id'],
                    job_data.get('status', 'pending'),
                    job_data.get('file_content'),
                    job_data.get('file_type')
                ))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Error creating processing job: {e}")
            return False
    
    @staticmethod
    def update_processing_status(processing_id: str, status: str, 
                               result_data: str = None, error: str = None) -> bool:
        """Update processing job status."""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE processing_jobs 
                    SET status = ?, updated_at = CURRENT_TIMESTAMP, 
                        result_data = ?, error = ?
                    WHERE processing_id = ?
                ''', (status, result_data, error, processing_id))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error updating processing status: {e}")
            return False
```

---

## 🔍 Query Optimization

### **Performance Indexes**

```sql
-- User queries
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Document configuration queries
CREATE INDEX idx_document_configs_created_by ON document_configs(created_by);
CREATE INDEX idx_document_configs_document_type ON document_configs(document_type);
CREATE INDEX idx_document_configs_created_at ON document_configs(created_at);

-- Processing job queries
CREATE INDEX idx_processing_jobs_user_id ON processing_jobs(user_id);
CREATE INDEX idx_processing_jobs_document_id ON processing_jobs(document_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);
CREATE INDEX idx_processing_jobs_created_at ON processing_jobs(created_at);
CREATE INDEX idx_processing_jobs_updated_at ON processing_jobs(updated_at);

-- Composite indexes for common query patterns
CREATE INDEX idx_processing_jobs_user_status ON processing_jobs(user_id, status);
CREATE INDEX idx_processing_jobs_status_created ON processing_jobs(status, created_at);
```

### **Common Query Patterns**

```sql
-- Get user's recent processing jobs
SELECT pj.processing_id, pj.status, pj.created_at, pj.updated_at,
       dc.document_name, pj.result_data, pj.error
FROM processing_jobs pj
JOIN document_configs dc ON pj.document_id = dc.document_id
WHERE pj.user_id = ?
ORDER BY pj.created_at DESC
LIMIT 50;

-- Get processing statistics by document type
SELECT dc.document_type, dc.document_name,
       COUNT(*) as total_jobs,
       SUM(CASE WHEN pj.status = 'completed' THEN 1 ELSE 0 END) as completed_jobs,
       SUM(CASE WHEN pj.status = 'failed' THEN 1 ELSE 0 END) as failed_jobs,
       AVG(julianday(pj.updated_at) - julianday(pj.created_at)) * 24 * 60 as avg_processing_minutes
FROM processing_jobs pj
JOIN document_configs dc ON pj.document_id = dc.document_id
WHERE pj.created_at >= date('now', '-30 days')
GROUP BY dc.document_type, dc.document_name
ORDER BY total_jobs DESC;

-- Get active processing jobs
SELECT pj.processing_id, pj.document_id, pj.user_id, pj.created_at,
       dc.document_name
FROM processing_jobs pj
JOIN document_configs dc ON pj.document_id = dc.document_id
WHERE pj.status IN ('pending', 'processing')
ORDER BY pj.created_at ASC;
```

---

## 🔒 Data Security & Privacy

### **Security Measures**

1. **Password Security**
   ```python
   from passlib.context import CryptContext
   
   pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
   
   # Hash password before storage
   password_hash = pwd_context.hash(plain_password)
   
   # Verify password during authentication
   is_valid = pwd_context.verify(plain_password, stored_hash)
   ```

2. **SQL Injection Prevention**
   ```python
   # Always use parameterized queries
   cursor.execute('''
       SELECT * FROM users WHERE username = ? AND role = ?
   ''', (username, role))
   
   # Never use string formatting
   # cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")  # DANGEROUS!
   ```

3. **Foreign Key Constraints**
   ```sql
   PRAGMA foreign_keys = ON;  -- Enable referential integrity
   ```

### **Data Privacy**

1. **Sensitive Data Handling**
   - Passwords are bcrypt hashed (never stored in plain text)
   - Document content stored as BLOB with appropriate access controls
   - Processing results can contain sensitive business data

2. **Data Retention**
   ```python
   def cleanup_old_processing_jobs(days_old: int = 90):
       """Clean up old processing jobs for privacy compliance."""
       with get_db_connection() as conn:
           cursor = conn.cursor()
           cursor.execute('''
               DELETE FROM processing_jobs 
               WHERE created_at < date('now', '-{} days')
           '''.format(days_old))
           conn.commit()
           return cursor.rowcount
   ```

---

## 📈 Database Maintenance

### **Backup Strategy**

```python
import shutil
from datetime import datetime

def backup_database():
    """Create database backup."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f"backups/database_backup_{timestamp}.db"
    
    try:
        shutil.copy2(settings.DATABASE_PATH, backup_path)
        print(f"Database backed up to: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"Backup failed: {e}")
        return None

def vacuum_database():
    """Optimize database by reclaiming space."""
    with get_db_connection() as conn:
        conn.execute("VACUUM")
        conn.commit()
        print("Database vacuumed successfully")
```

### **Health Checks**

```python
def check_database_health() -> Dict[str, Any]:
    """Check database health and integrity."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check table counts
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM document_configs")
            config_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM processing_jobs")
            job_count = cursor.fetchone()[0]
            
            # Check integrity
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]
            
            return {
                "status": "healthy" if integrity_result == "ok" else "unhealthy",
                "user_count": user_count,
                "config_count": config_count,
                "job_count": job_count,
                "integrity": integrity_result,
                "database_size": os.path.getsize(settings.DATABASE_PATH)
            }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }
```

---

## 🔄 Migration Strategy

### **Schema Versioning**

```python
def get_schema_version() -> str:
    """Get current schema version."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM metadata WHERE key = 'schema_version'")
            row = cursor.fetchone()
            return row[0] if row else "1.0"
    except:
        return "1.0"

def migrate_schema(target_version: str):
    """Migrate schema to target version."""
    current_version = get_schema_version()
    
    if current_version == target_version:
        print(f"Schema already at version {target_version}")
        return
    
    # Apply migrations based on version
    migrations = {
        "1.1": migrate_to_1_1,
        "2.0": migrate_to_2_0
    }
    
    if target_version in migrations:
        migrations[target_version]()
        update_schema_version(target_version)

def migrate_to_1_1():
    """Migration to version 1.1 - Add metadata table."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
```

---

## 📚 Related Documentation

- [System Architecture](system-architecture.md)
- [API Design](../api-design/endpoint-design.md)
- [Authentication](../api-design/authentication.md)
- [Technical Design](../technical-design.md)

---

**Document Maintained By**: OCR Document Processing Team  
**Last Updated**: December 2025  
**Next Review**: March 2026
