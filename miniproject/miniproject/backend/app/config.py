import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import List

# Automatically load environment variables from backend/.env or root .env
for p in [
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env")),
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env")),
    ".env",
    "backend/.env"
]:
    if os.path.exists(p):
        load_dotenv(p, override=True)

class Settings(BaseSettings):
    PROJECT_NAME: str = "NEP 2020 AI Timetable Generation System"
    PROJECT_ID: str = "SIH25091"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Database: SQLite by default for zero-config run, or MySQL url if configured
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./timetable.db")
    
    # JWT Auth Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "academic-nep2020-sih25091-secret-key-super-secure-32bytes!")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    # Academic defaults
    DEFAULT_WORKING_DAYS: int = 6  # Mon to Sat
    DEFAULT_PERIODS_PER_DAY: int = 8
    DEFAULT_SLOT_DURATION_MINUTES: int = 50
    DEFAULT_START_TIME: str = "09:00"
    DEFAULT_LUNCH_PERIOD: int = 4 # Period 4 is lunch (12:30 - 01:20)
    
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Email & SMTP Configuration
    SMTP_HOST: str = os.getenv("SMTP_HOST", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL: str = os.getenv("SMTP_FROM_EMAIL", "noreply@timetable.edu")
    SMTP_FROM_NAME: str = os.getenv("SMTP_FROM_NAME", "NEP 2020 AI Timetable System")
    SMTP_USE_TLS: bool = os.getenv("SMTP_USE_TLS", "True").lower() in ("true", "1", "yes")
    SMTP_USE_SSL: bool = os.getenv("SMTP_USE_SSL", "False").lower() in ("true", "1", "yes")
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    
    # Optional External AI API Key (Core system operates offline via rule engine fallback)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
