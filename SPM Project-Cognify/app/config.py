"""Configuration settings for the Cognify application."""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    database_url: str = "sqlite:///./cognify.db"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # Google Gemini API
    google_api_key: Optional[str] = None
    
    # JWT
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Application
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 3001
    frontend_url: str = "http://localhost:7000"
    
    # CORS
    allowed_origins: list = ["http://localhost:7000", "http://localhost:3000", "http://localhost:8080"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
