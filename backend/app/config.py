from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_name: str = "DataLens AI API"
    environment: str = "development"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    database_url: str = f"sqlite:///{BASE_DIR / 'analysis.db'}"
    max_upload_mb: int = 10
    max_csv_rows: int = 250_000
    max_csv_columns: int = 200
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    log_level: str = "INFO"
    json_logs: bool = True
    upload_dir: Path = BASE_DIR / "uploads"
    report_dir: Path = BASE_DIR / "reports"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
