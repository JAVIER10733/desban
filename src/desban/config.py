from __future__ import annotations

from functools import lru_cache
from typing import Any

from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "desban"
    app_env: str = "development"
    log_level: str = "INFO"

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    database_url: PostgresDsn = PostgresDsn(
        "postgresql+asyncpg://desban:desban@localhost:5432/desban"
    )
    database_pool_size: int = 10
    database_max_overflow: int = 20

    redis_url: str = "redis://localhost:6379/0"

    crypto_key_hex: str = Field(default="0" * 64)
    crypto_salt: str = "dev-salt"

    sla_alerta_h: int = 24
    sla_reintento_h: int = 72
    sla_cierre_h: int = 168

    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    email_from: str = "no-reply@desban.local"
    email_smtp_host: str = "localhost"
    email_smtp_port: int = 1025
    email_smtp_user: str = ""
    email_smtp_pass: str = ""
    whatsapp_cloud_token: str = ""
    whatsapp_phone_number_id: str = ""

    precio_verde_centavos: int = 1500
    precio_amarillo_centavos: int = 800
    precio_rojo_centavos: int = 2000

    reembolso_verde_pct: int = 60
    reembolso_amarillo_pct: int = 70
    reembolso_rojo_pct: int = 0

    @field_validator("api_cors_origins", mode="before")
    @classmethod
    def _parse_cors(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            import json
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return [str(x) for x in parsed]
            except json.JSONDecodeError:
                return [s.strip() for s in v.split(",") if s.strip()]
        if isinstance(v, list):
            return [str(x) for x in v]
        return []

    @field_validator("crypto_key_hex")
    @classmethod
    def _validate_key(cls, v: str) -> str:
        if len(v) != 64:
            raise ValueError("crypto_key_hex debe tener 64 caracteres hex (32 bytes)")
        try:
            bytes.fromhex(v)
        except ValueError as e:
            raise ValueError("crypto_key_hex no es hexadecimal válido") from e
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()