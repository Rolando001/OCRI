"""Verificación tipada de conectividad de base de datos."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, OperationalError, TimeoutError

from core.dependencies import get_logger
from database.session import get_engine


@dataclass(frozen=True)
class DatabaseHealth:
    available: bool
    category: str


def check_database_health() -> DatabaseHealth:
    """Ejecuta SELECT 1 y clasifica fallos sin exponer detalles sensibles."""
    logger = get_logger()
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return DatabaseHealth(available=True, category="ok")
    except TimeoutError:
        logger.error("database_health_timeout")
        return DatabaseHealth(available=False, category="timeout")
    except OperationalError:
        logger.error("database_health_operational_error")
        return DatabaseHealth(available=False, category="operational")
    except DBAPIError:
        logger.error("database_health_authentication_or_driver_error")
        return DatabaseHealth(available=False, category="database")
