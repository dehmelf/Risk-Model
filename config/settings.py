"""Application settings using Pydantic BaseSettings"""
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Global configuration loaded from environment variables or .env file"""
    database_url: str = "sqlite:///./risk.db"
    redis_url: str = "redis://localhost:6379/0"
    alpha_vantage_api_key: Optional[str] = None
    slack_webhook_url: Optional[str] = None
    sendgrid_api_key: Optional[str] = None
    env: str = "development"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
