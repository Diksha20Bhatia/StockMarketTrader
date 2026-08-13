from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    PROJECT_NAME: str = "Stock Investment Dashboard"
    VERSION: str = "1.0.0"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Database
    DATABASE_URL: str
    
    # JWT Authentication
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Google ADK
    GOOGLE_API_KEY: str
    GOOGLE_MODEL: str = "gemini-pro"
    
    # Alpha Vantage
    ALPHA_VANTAGE_API_KEY: str
    
    # NewsAPI
    NEWS_API_KEY: str
    
    # Groww Broker
    GROWW_API_KEY: str = ""
    GROWW_API_SECRET: str = ""
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    
    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = ""
    
    # MCP Server URLs
    MARKET_DATA_MCP_URL: str = "http://localhost:8001"
    BROKER_MCP_URL: str = "http://localhost:8002"
    NEWS_MCP_URL: str = "http://localhost:8003"
    NOTIFY_MCP_URL: str = "http://localhost:8004"
    
    # Investment Planning Guardrails
    MAX_STOCK_ALLOCATION_PERCENT: int = 10
    MAX_SECTOR_ALLOCATION_PERCENT: int = 25
    
    # Scheduler
    DAILY_REFRESH_TIME: str = "09:00"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()