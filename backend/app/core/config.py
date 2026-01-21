"""
Configuration management for the AI Agent Platform
Supports environment-based configuration with sensible defaults
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "AI Agent Workflow Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/ai_agents",
        env="DATABASE_URL"
    )
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # JWT Security
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # LLM Configuration
    LLM_PROVIDER: str = Field(default="local", env="LLM_PROVIDER")  # local, openai, anthropic
    MISTRAL_ENDPOINT: str = Field(default="http://localhost:8001", env="MISTRAL_ENDPOINT")
    CODELLAMA_ENDPOINT: str = Field(default="http://localhost:8002", env="CODELLAMA_ENDPOINT")
    LLM_MAX_TOKENS: int = 2048
    LLM_TEMPERATURE: float = 0.7
    
    # GPU Configuration
    GPU_DEVICE_IDS: str = Field(default="0", env="GPU_DEVICE_IDS")  # comma-separated
    GPU_MEMORY_FRACTION: float = 0.8
    GPU_ENABLE_MEMORY_GROWTH: bool = True
    
    # Celery Configuration
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/1", env="CELERY_RESULT_BACKEND")
    
    # Memory Configuration
    VECTOR_DB_PROVIDER: str = Field(default="qdrant", env="VECTOR_DB_PROVIDER")  # qdrant, chroma
    QDRANT_URL: str = Field(default="http://localhost:6333", env="QDRANT_URL")
    VECTOR_DIM: int = 768
    
    # Billing Configuration
    BILLING_ENABLED: bool = Field(default=True, env="BILLING_ENABLED")
    DEFAULT_PLAN: str = "starter"  # starter, pro, enterprise
    TOKEN_PRICE_PER_1K: float = 0.001
    
    # Email Configuration
    SMTP_SERVER: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    SMTP_PORT: int = Field(default=587, env="SMTP_PORT")
    SMTP_USERNAME: str = Field(default="", env="SMTP_USERNAME")
    SMTP_PASSWORD: str = Field(default="", env="SMTP_PASSWORD")
    SMTP_FROM_EMAIL: str = Field(default="noreply@aiagentzd.com", env="SMTP_FROM_EMAIL")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    # Tenant Settings
    MAX_AGENTS_PER_TENANT: int = 100
    MAX_WORKFLOWS_PER_TENANT: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
