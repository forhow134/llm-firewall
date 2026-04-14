"""
Configuration management for LLM-Firewall
"""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "LLM-Firewall"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"
    
    # API
    api_v1_prefix: str = "/api/v1"
    
    # Database (SQLite for lightweight deployment)
    database_url: str = "sqlite:///./data/llm_firewall.db"
    
    # Cache (Memory cache for lightweight deployment)
    cache_type: str = "memory"  # memory / redis
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl: int = 3600  # 1 hour
    cache_max_size: int = 1000
    
    # LLM APIs
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llm_model: str = "gpt-4"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Detection settings
    rule_detector_weight: float = 0.4
    llm_detector_weight: float = 0.6
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
