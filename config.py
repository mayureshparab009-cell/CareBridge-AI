import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class BaseConfig:
    """Base configuration shared across all environments."""

    APP_NAME = "CareBridge AI"
    TAGLINE = "Bridging the gap between hospital discharge and complete recovery."
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-only-carebridge-change-in-production-key"

    # Database: SQLite default, PostgreSQL-compatible SQLAlchemy URL
    _db_url = os.environ.get("DATABASE_URL")
    if not _db_url:
        _db_url = f"sqlite:///{(BASE_DIR / 'instance' / 'carebridge.db').as_posix()}"
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    # Private document & report storage (never inside /static)
    UPLOAD_FOLDER = str((BASE_DIR / os.environ.get("UPLOAD_FOLDER", "storage")).resolve())
    REPORTS_FOLDER = str((BASE_DIR / os.environ.get("REPORTS_FOLDER", "reports")).resolve())
    SAMPLE_DOCS_FOLDER = str((BASE_DIR / "sample_data" / "synthetic_documents").resolve())

    MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "16"))
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf"}

    # Session & Cookie Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # AI / OCR / Translation Configuration (optional external providers)
    TESSERACT_CMD = os.environ.get("TESSERACT_CMD", "").strip()
    SPACY_MODEL = os.environ.get("SPACY_MODEL", "en_core_web_sm").strip()
    ENABLE_EXTERNAL_TRANSLATION = os.environ.get("ENABLE_EXTERNAL_TRANSLATION", "false").lower() == "true"
    TRANSLATION_PROVIDER = os.environ.get("TRANSLATION_PROVIDER", "local_glossary").strip()
    LLM_API_BASE_URL = os.environ.get("LLM_API_BASE_URL", "").strip()
    LLM_API_KEY = os.environ.get("LLM_API_KEY", "").strip()
    LLM_MODEL = os.environ.get("LLM_MODEL", "").strip()

    SUPPORTED_LANGUAGES = {
        "en": "English",
        "hi": "हिन्दी (Hindi)",
        "mr": "मराठी (Marathi)",
    }


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SERVER_NAME = "localhost"


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
