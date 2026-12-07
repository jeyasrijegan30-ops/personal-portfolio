"""Application configuration settings for development, testing, and production."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"

# Load local .env file if present (never committed to Git).
load_dotenv(BASE_DIR / ".env")


def _normalize_database_url(raw_url: str | None) -> str:
    """Normalize DATABASE_URL for SQLAlchemy and default to local SQLite."""
    if not raw_url:
        INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(INSTANCE_DIR / 'portfolio.db').as_posix()}"

    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql://", 1)

    return raw_url


def _resolve_excel_path(raw_path: str | None) -> str:
    """Resolve the private Excel workbook path outside static/."""
    if not raw_path:
        target = INSTANCE_DIR / "exports" / "contact_submissions.xlsx"
    else:
        candidate = Path(raw_path)
        target = candidate if candidate.is_absolute() else (BASE_DIR / candidate)
    target.parent.mkdir(parents=True, exist_ok=True)
    return str(target)


class BaseConfig:
    """Shared baseline configuration."""

    SECRET_KEY: str = os.environ.get("SECRET_KEY") or "dev-only-change-before-production-key"
    ADMIN_PASSWORD: str | None = os.environ.get("ADMIN_PASSWORD") or None
    SQLALCHEMY_DATABASE_URI: str = _normalize_database_url(os.environ.get("DATABASE_URL"))
    EXCEL_EXPORT_PATH: str = _resolve_excel_path(os.environ.get("EXCEL_EXPORT_PATH"))
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ENGINE_OPTIONS: dict = {
        "pool_pre_ping": True,
    }

    # CSRF & Session Security
    WTF_CSRF_ENABLED: bool = True
    WTF_CSRF_TIME_LIMIT: int = 3600
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"
    SESSION_COOKIE_SECURE: bool = False

    # Application defaults
    DEBUG: bool = False
    TESTING: bool = False
    MAX_CONTENT_LENGTH: int = 1 * 1024 * 1024  # 1 MB request cap
    DUPLICATE_SUBMISSION_WINDOW_SECONDS: int = 600  # 10 minutes


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG: bool = os.environ.get("FLASK_DEBUG", "0") == "1"
    SEND_FILE_MAX_AGE_DEFAULT: int = 0


class ProductionConfig(BaseConfig):
    """Production configuration (e.g., Render)."""

    DEBUG: bool = False
    SESSION_COOKIE_SECURE: bool = os.environ.get("SESSION_COOKIE_SECURE", "1") == "1"

    def __init__(self) -> None:
        secret = os.environ.get("SECRET_KEY")
        if not secret or secret == "dev-only-change-before-production-key":
            raise RuntimeError(
                "SECRET_KEY environment variable must be set to a strong random value in production."
            )
        self.SECRET_KEY = secret


class TestingConfig(BaseConfig):
    """Automated test suite configuration."""

    TESTING: bool = True
    DEBUG: bool = False
    SECRET_KEY: str = "test-suite-secret-key"
    ADMIN_PASSWORD: str = "test-admin-secret"
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"
    WTF_CSRF_ENABLED: bool = True


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
