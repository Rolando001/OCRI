"""Fuente única de configuración basada exclusivamente en variables de entorno."""

from __future__ import annotations

from functools import lru_cache

from pydantic import AnyUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from config.constants import Environment, SECRET_MINIMUM_LENGTH
from core.exceptions import ConfigurationException


class Settings(BaseSettings):
    """Configuración inmutable validada al iniciar el proceso."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(min_length=1, max_length=120)
    app_version: str = Field(min_length=1, max_length=40)
    environment: Environment
    debug: bool
    secret_key: SecretStr
    database_url: str = Field(min_length=1)
    supabase_url: AnyUrl
    supabase_publishable_key: SecretStr
    jwt_secret: SecretStr
    jwt_algorithm: str = Field(min_length=1, max_length=20)
    jwt_expire_minutes: int = Field(gt=0, le=1_440)
    log_level: str = Field(pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    timezone: str = Field(min_length=1, max_length=80)
    log_file: str = Field(min_length=1, max_length=300)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        if not value.startswith(("postgresql+psycopg://", "postgresql://", "sqlite://")):
            raise ValueError("DATABASE_URL debe ser una URL válida de SQLAlchemy.")
        return value

    @model_validator(mode="after")
    def validate_production_safety(self) -> "Settings":
        if self.environment is Environment.PRODUCTION:
            if self.debug:
                raise ValueError("DEBUG debe ser false en producción.")
            if not self.database_url.startswith(("postgresql+psycopg://", "postgresql://")):
                raise ValueError("Producción requiere PostgreSQL/Supabase.")
            if len(self.secret_key.get_secret_value()) < SECRET_MINIMUM_LENGTH:
                raise ValueError("SECRET_KEY no alcanza la longitud mínima de producción.")
            if len(self.jwt_secret.get_secret_value()) < SECRET_MINIMUM_LENGTH:
                raise ValueError("JWT_SECRET no alcanza la longitud mínima de producción.")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Obtiene la única instancia de configuración para el ciclo de vida del proceso."""
    try:
        return Settings()
    except Exception as exc:
        raise ConfigurationException("No se pudo cargar la configuración de entorno.") from exc
