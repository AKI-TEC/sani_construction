import os
from dotenv import load_dotenv

load_dotenv()


def database_url():
    """Accept Railway and local PostgreSQL URLs with the psycopg v3 driver."""
    url = os.getenv("DATABASE_URL", "sqlite:///smart_expense.db")
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url.removeprefix("postgres://")
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url.removeprefix("postgresql://")
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")
    APP_CURRENCY = os.getenv("APP_CURRENCY", "INR")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
    WTF_CSRF_TIME_LIMIT = 3600
