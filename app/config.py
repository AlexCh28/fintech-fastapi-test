"""Application settings loaded from environment."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = "postgresql://fintech:fintech@localhost:5432/fintech"
    debug: bool = False
    project_name: str = "Fintech API"
    api_key: str = "default-api-key-change-in-production"


settings = Settings()
