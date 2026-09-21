import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "detector.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
UPLOAD_FOLDER = BASE_DIR / "uploads"

# Ensure directories exist
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
(BASE_DIR / "database").mkdir(parents=True, exist_ok=True)

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "academic-project-secret-key-ai-detector-2026")
    UPLOAD_FOLDER = UPLOAD_FOLDER
    DATABASE_PATH = DATABASE_PATH
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max image upload size
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    CORS_HEADERS = "Content-Type"
    PORT = int(os.environ.get("PORT", 5000))
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1")
