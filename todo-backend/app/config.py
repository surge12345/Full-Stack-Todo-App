"""
Configuration settings.
Centralizes all configurable parameters for easy maintenance.
"""

from pydantic_settings import BaseSettings
from typing import List, Optional

class Settings(BaseSettings):
    """
    Application settings configuration using Pydantic.
    Environment variables overrides default values.
    """
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Todo Backend API"
    
    # Security Configuration
    SECRET_KEY: str = "my-secret-key-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database Configuration (SQLite for simplicity, can be upgraded to PostgreSQL)
    DATABASE_URL: str = "sqlite:///./todo_app.db"
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    class Config:
        case_sensitive = True
        env_file = ".env"

# Creation of the global settings instance
settings = Settings()