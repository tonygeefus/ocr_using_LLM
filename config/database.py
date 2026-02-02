"""
Database configuration and initialization.
"""
import sqlite3
from typing import Optional
from config.settings import settings


def get_db_connection():
    """Get a database connection."""
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize the database with required tables."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add created_at column if it doesn't exist (for existing databases)
        try:
            cursor.execute('ALTER TABLE users ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP')
        except sqlite3.OperationalError:
            # Column already exists
            pass
        
        # Document Configurations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS document_configs (
                document_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                document_name TEXT NOT NULL,
                webhook TEXT NOT NULL,
                fields TEXT NOT NULL,
                created_by TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                document_sample BLOB,
                document_type TEXT,
                field_structure_version TEXT DEFAULT '1.0',
                enhanced_fields TEXT,
                sample_json_structure TEXT,
                FOREIGN KEY (user_id) REFERENCES users (username)
            )
        ''')
        
        # Add new columns for enhanced field support (for existing databases)
        try:
            cursor.execute('ALTER TABLE document_configs ADD COLUMN document_type TEXT')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE document_configs ADD COLUMN field_structure_version TEXT DEFAULT "1.0"')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE document_configs ADD COLUMN enhanced_fields TEXT')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE document_configs ADD COLUMN sample_json_structure TEXT')
        except sqlite3.OperationalError:
            pass
        
        # Processing Jobs table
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
        
        # Insert default users if not exists
        default_users = [
            ('admin', 'admin123', 'admin'),
            ('administrator', 'admin123', 'admin'),
            ('user', 'user123', 'user'),
            ('enduser', 'user123', 'user')
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO users (username, password, role)
            VALUES (?, ?, ?)
        ''', default_users)
        
        conn.commit()


def close_db_connection(conn: Optional[sqlite3.Connection]):
    """Close database connection if it exists."""
    if conn:
        conn.close()
