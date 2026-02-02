"""
Authentication and authorization utilities.
"""
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from config.settings import settings
from config.database import get_db_connection


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Authenticate a user with username and password."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT username, password, role FROM users WHERE username = ?', 
            (username,)
        )
        user = cursor.fetchone()
        
        if not user:
            return None
        
        # For now, we're using plain text passwords (as in original code)
        # In production, you should hash passwords
        if user['password'] != password:
            return None
        
        return {
            "username": user['username'],
            "role": user['role']
        }


def get_user_by_username(username: str) -> Optional[dict]:
    """Get user by username."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                'SELECT username, role, created_at FROM users WHERE username = ?', 
                (username,)
            )
        except sqlite3.OperationalError:
            # Fallback for databases without created_at column
            cursor.execute(
                'SELECT username, role FROM users WHERE username = ?', 
                (username,)
            )
        
        user = cursor.fetchone()
        
        if user:
            user_dict = dict(user)
            # Add created_at if missing
            if 'created_at' not in user_dict:
                user_dict['created_at'] = None
            return user_dict
        return None
