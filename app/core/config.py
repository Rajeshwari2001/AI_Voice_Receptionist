from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="AI Voice Receptionist")
    app_version: str = Field(default="0.1.0")
    environment: Literal["development", "test", "production"] = Field(default="development")
    frontend_url: str = Field(default="http://localhost:3000")
    openai_api_key: SecretStr | None = Field(default=None)
    openai_base_url: str = Field(default="https://api.openai.com")
    openai_realtime_model: str = Field(default="gpt-realtime")
    openai_realtime_voice: str = Field(default="marin")
    openai_request_timeout_seconds: float = Field(default=15.0, gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()