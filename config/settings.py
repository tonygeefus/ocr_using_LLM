"""
Application configuration settings.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # SAP BTP AI Service Configuration
    SAP_AI_API_URL: str = os.getenv("SAP_AI_API_URL", "")
    SAP_CLIENT_ID: str = os.getenv("SAP_CLIENT_ID", "")
    SAP_CLIENT_SECRET: str = os.getenv("SAP_CLIENT_SECRET", "")
    SAP_AUTH_URL: str = os.getenv("SAP_AUTH_URL", "")
    SAP_IDENTITY_ZONE: str = os.getenv("SAP_IDENTITY_ZONE", "")
    SAP_IDENTITY_ZONE_ID: str = os.getenv("SAP_IDENTITY_ZONE_ID", "")
    SAP_APP_NAME: str = os.getenv("SAP_APP_NAME", "")
    
    # Application Configuration
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "document_processing.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    RESOURCE_GROUP_ID: str = os.getenv("RESOURCE_GROUP_ID", "default")
    
    # Deployment Configuration
    DEPLOYMENT_URL: str = os.getenv("DEPLOYMENT_URL", "")
    
    # JWT Configuration
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 30
    
    @classmethod
    def validate_required_settings(cls) -> None:
        """Validate that all required settings are present."""
        required_settings = [
            "SAP_AI_API_URL",
            "SAP_CLIENT_ID", 
            "SAP_CLIENT_SECRET",
            "SAP_AUTH_URL",
            "DEPLOYMENT_URL"
        ]
        
        missing_settings = []
        for setting in required_settings:
            if not getattr(cls, setting):
                missing_settings.append(setting)
        
        if missing_settings:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_settings)}")


# Global settings instance
settings = Settings()
