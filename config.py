"""
Configuration settings for the Car Finder Agent Network
"""
import os
import logging
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pydantic import validator

logger = logging.getLogger(__name__)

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
    
    @validator('openai_api_key')
    def validate_openai_key(cls, v):
        if not v:
            logger.warning("OpenAI API key not set. Set OPENAI_API_KEY environment variable.")
        elif len(v) < 20:
            logger.warning("OpenAI API key appears to be invalid (too short).")
        return v
    
    @validator('email_password')
    def validate_email_password(cls, v):
        if v and len(v) < 8:
            logger.warning("Email password appears to be too short for app password.")
        return v
    
    class Config:
        env_file = ".env"
        # Don't log sensitive values
        fields = {
            'openai_api_key': {'env': 'OPENAI_API_KEY'},
            'email_password': {'env': 'EMAIL_PASSWORD'}
        }

# Create settings instance
settings = Settings()

# Security check on startup
def check_security():
    """Check for common security issues"""
    issues = []
    
    if not settings.openai_api_key:
        issues.append("OpenAI API key not set")
    
    if settings.openai_api_key and settings.openai_api_key.startswith("sk-") and len(settings.openai_api_key) < 50:
        issues.append("OpenAI API key appears to be invalid")
    
    if settings.email_password and len(settings.email_password) < 8:
        issues.append("Email password appears to be too short")
    
    if issues:
        logger.warning(f"Security issues detected: {', '.join(issues)}")
    
    return len(issues) == 0

# Run security check
check_security()
