"""Fábricas de dependencias compartidas para las capas posteriores."""

from __future__ import annotations

from functools import lru_cache

from loguru import Logger

from config.database import DatabaseManager, get_database_manager
from config.logging import configure_logging
from config.security import PasswordHasher, TokenService
from config.settings import Settings, get_settings


def get_application_settings() -> Settings:
    """Entrega la configuración central validada."""
    return get_settings()


def get_database() -> DatabaseManager:
    """Entrega el administrador único de infraestructura SQLAlchemy."""
    return get_database_manager()


@lru_cache(maxsize=1)
def get_logger() -> Logger:
    """Entrega el logger centralizado, inicializado una sola vez."""
    return configure_logging(get_application_settings())


@lru_cache(maxsize=1)
def get_password_hasher() -> PasswordHasher:
    """Entrega el servicio reutilizable de hash de contraseñas."""
    return PasswordHasher()


@lru_cache(maxsize=1)
def get_token_service() -> TokenService:
    """Entrega el servicio JWT configurado para el proceso."""
    return TokenService(get_application_settings())
