import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, field_validator

class Settings(BaseSettings):
    PROJECT_NAME: str = "WhatsApp Business Assistant"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Security & Authentication
    SECRET_KEY: str = "whatsapp-business-assistant-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = "sqlite:///./wp_assistant.db"
    
    # AI Provider Settings
    AI_PROVIDER: str = "mock"  # 'gemini', 'openai', 'anthropic', or 'mock'
    DEFAULT_AI_MODEL: str = "gemini-1.5-flash"
    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    AI_TEMPERATURE: float = 0.2
    MAX_TOKENS: int = 500
    
    # WhatsApp Provider Settings
    WHATSAPP_PROVIDER: str = "mock"  # 'meta' or 'mock'
    META_WA_API_VERSION: str = "v20.0"
    META_WA_API_BASE_URL: str = "https://graph.facebook.com"
    WHATSAPP_WEBHOOK_VERIFY_TOKEN: str = "wp_verify_token_secure_2026"
    WHATSAPP_APP_SECRET: Optional[str] = None
    
    # Privacy & Data Retention
    DATA_RETENTION_DAYS: int = 90
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        "*"
    ]

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "allow"

settings = Settings()
