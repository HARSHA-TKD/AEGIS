from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Aegis API"
    environment: str = "development"
    api_prefix: str = "/api"

    database_url: str = "postgresql+psycopg://aegis:aegis@localhost:5432/aegis"

    secret_key: str = "dev-only-change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    idle_timeout_minutes: int = 30
    enable_scheduler: bool = True
    password_reset_expire_minutes: int = 30
    admin_vault_code: str = "UkVWRU5UTEE="
    frontend_url: str = "http://localhost:5173"

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    smtp_starttls: bool = True

    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    github_token: str | None = None
    scan_max_files: int = 200
    scan_max_file_bytes: int = 262_144

    ai_enabled: bool = True
    ai_provider: str = "ollama"
    ai_model: str = "qwen2.5-coder:1.5b"
    ai_base_url: str = "http://127.0.0.1:11434"
    ai_api_key: str | None = None
    ai_timeout_seconds: int = 120
    ai_temperature: float = 0.3
    ai_max_history_messages: int = 25
    ai_keep_alive_seconds: int = 300
    ai_num_ctx: int = 8192

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
