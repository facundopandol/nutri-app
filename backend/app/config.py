from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "sqlite:///./nutri.db"
    cors_origins: str = "http://localhost:5173"
    usda_api_key: str = "DEMO_KEY"


settings = Settings()
