"""
Central configuration management using Pydantic Settings.
All config is loaded from environment variables / .env file.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "Agentic HR AI Platform"
    app_env: str = "development"
    app_port: int = 8000
    debug: bool = True
    secret_key: str = "change-me-in-production"

    # Database
    database_url: str = "postgresql://hr_user:hr_password@localhost:5432/hr_platform_db"

    # AI Configuration (Gemini)
    gemini_api_key: str = ""
    ai_model: str = "gemini-1.5-pro"
    ai_max_tokens: int = 1000

    # JWT
    jwt_secret: str = "jwt-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "hr-bot@company.com"

    # File Upload
    max_upload_size_mb: int = 10
    upload_dir: str = "./uploads"

    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
