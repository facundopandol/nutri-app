from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./nutri.db"
    cors_origins: str = "http://localhost:5173"
    usda_api_key: str = "DEMO_KEY"
    secret_key: str = Field(min_length=32)


settings = Settings()