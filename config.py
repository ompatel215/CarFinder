"""
Configuration settings for the Car Finder Agent Network
"""
import os
from typing import Dict, Any
from pydantic import BaseSettings

class Settings(BaseSettings):
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Database Configuration
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./carfinder.db")
    
    # Web Scraping Configuration
    scraping_delay: int = int(os.getenv("SCRAPING_DELAY", "1"))
    max_concurrent_requests: int = int(os.getenv("MAX_CONCURRENT_REQUESTS", "5"))
    
    # Email Configuration
    smtp_server: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    email_username: str = os.getenv("EMAIL_USERNAME", "")
    email_password: str = os.getenv("EMAIL_PASSWORD", "")
    
    # Agent Configuration
    max_listings_per_search: int = int(os.getenv("MAX_LISTINGS_PER_SEARCH", "50"))
    filter_confidence_threshold: float = float(os.getenv("FILTER_CONFIDENCE_THRESHOLD", "0.7"))
    
    class Config:
        env_file = ".env"

settings = Settings()
