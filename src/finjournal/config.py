from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="forbid", hide_input_in_errors=True)
    database_url: SecretStr = Field(min_length=10)
    broker_url: SecretStr = Field(min_length=8)
    cache_url: SecretStr = Field(min_length=8)
    jwt_secret: SecretStr = Field(min_length=32)
    db_password: SecretStr | None = None
    mq_password: SecretStr | None = None
    grafana_password: SecretStr | None = None
    port: int = Field(default=8000, ge=1, le=65535)
    app_env: Literal["local", "development", "test", "stage"] = "development"
    app_version: str = "1.0.0"
    smtp_host: str = "mail"
    smtp_port: int = 1025
    ttl: int = Field(default=5, ge=1, le=60)
    attempts: int = Field(default=4, ge=1, le=8)
    trace_url: str = ""
    sample_rate: float = Field(default=1, ge=0, le=1)
    max_body: int = 16384
    login_rate: int = 30
