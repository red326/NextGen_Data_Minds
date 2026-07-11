import os
import secrets
import logging

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


logger = logging.getLogger(__name__)


def _resolve_database_uri(raw: str | None) -> str:
    if not raw:
        fallback = "sqlite:///" + os.path.join(BASE_DIR, "database", "database.db")
        logger.info("DATABASE_URL not set, falling back to SQLite: %s", fallback)
        return fallback
    if raw.startswith("postgres://"):
        converted = raw.replace("postgres://", "postgresql://", 1)
        logger.info("Converted postgres:// URI to postgresql:// for SQLAlchemy compatibility")
        return converted
    return raw


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = _resolve_database_uri(os.environ.get("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Local file uploads are served from the filesystem.
    # To switch to Cloudinary or AWS S3 in the future:
    #   1. Install cloudinary / boto3.
    #   2. Add CLOUDINARY_URL or AWS_* env vars here.
    #   3. Replace the file-save logic in routes/admin.py with the
    #      cloud/SDK upload call — UPLOAD_FOLDER stays as a fallback.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
