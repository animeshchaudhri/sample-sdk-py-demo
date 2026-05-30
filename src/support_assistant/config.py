from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(_ENV_FILE), env_file_encoding="utf-8", extra="ignore")

    evalkit_key: str = ""
    evalkit_url: str = "https://api.syntropylabs.ai"
    service_name: str = "support-assistant"
    environment: str = "development"
    app_version: str = "0.1.0"

    llm_provider: str = "openai"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    model: str = "gpt-4o-mini"

    database_url: str = "sqlite:///./support_assistant.db"

    host: str = "0.0.0.0"
    port: int = 8088
    log_level: str = "INFO"


settings = Settings()
