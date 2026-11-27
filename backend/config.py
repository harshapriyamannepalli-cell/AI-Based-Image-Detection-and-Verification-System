```python
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

load_dotenv(PROJECT_ROOT / ".env")
load_dotenv(BASE_DIR / ".env")

DATABASE_PATH = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "database" / "detector.db")
    )
)

SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"

UPLOAD_FOLDER = Path(
    os.environ.get("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
)

MODEL_DIR = Path(
    os.environ.get("MODEL_DIR", str(BASE_DIR / "model"))
)

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-me-in-local-env-do-not-use-in-public"
    )

    UPLOAD_FOLDER = UPLOAD_FOLDER
    DATABASE_PATH = DATABASE_PATH
    MODEL_DIR = MODEL_DIR

    MAX_CONTENT_LENGTH = int(
        os.environ.get("MAX_UPLOAD_MB", "80")
    ) * 1024 * 1024

    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "webm", "mkv"}

    # Allow local development and the deployed frontend
    CORS_ORIGINS = os.environ.get(
        "CORS_ORIGINS",
        "http://127.0.0.1:3000,"
        "http://localhost:3000,"
        "http://127.0.0.1:5173,"
        "http://localhost:5173,"
        "https://ai-based-image-detection-and-2lyb.onrender.com"
    )

    CORS_HEADERS = "Content-Type"

    PORT = int(os.environ.get("PORT", 5000))

    DEBUG = os.environ.get(
        "FLASK_DEBUG", "False"
    ).lower() in ("true", "1")

    TOKEN_MAX_AGE_SECONDS = int(
        os.environ.get("TOKEN_MAX_AGE_SECONDS", str(7 * 24 * 3600))
    )