from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    APP_NAME: str = "CodeWise"

    APP_VERSION: str = "1.0.0"

    DEBUG: bool = True

    STORAGE_DIR: str = "storage"

    MAX_UPLOAD_SIZE_MB: int = 50

    MAX_EXTRACTED_FILES: int = 1000

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_TIMEOUT: int = 180

  
settings = Settings()


# Resolve storage directory
STORAGE_PATH = BASE_DIR / settings.STORAGE_DIR

UPLOAD_PATH = STORAGE_PATH / "uploads"

EXTRACTED_PATH = STORAGE_PATH / "extracted"

VECTOR_DB_PATH = STORAGE_PATH / "vector_db"

REPORT_PATH = STORAGE_PATH / "reports"


# Ensure storage directories exist
for directory in [
    UPLOAD_PATH,
    EXTRACTED_PATH,
    VECTOR_DB_PATH,
    REPORT_PATH
]:
    directory.mkdir(parents=True, exist_ok=True)