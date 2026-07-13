"""Infraestructura SQLAlchemy 2.x para PostgreSQL/Supabase."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from functools import lru_cache
from typing import Any

from sqlalchemy import Engine, create_engine as sqlalchemy_create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, scoped_session, sessionmaker

from config.constants import (
    DEFAULT_DATABASE_MAX_OVERFLOW,
    DEFAULT_DATABASE_POOL_RECYCLE_SECONDS,
    DEFAULT_DATABASE_POOL_SIZE,
    DEFAULT_DATABASE_POOL_TIMEOUT_SECONDS,
)
from config.settings import Settings, get_settings
from core.exceptions import DatabaseException


class Base(DeclarativeBase):
    """Base declarativa única para los modelos que se incorporarán en etapas posteriores."""


def create_engine(settings: Settings) -> Engine:
    """Crea un engine SQLAlchemy con pool seguro y verificaciones de conexión."""
    options: dict[str, Any] = {"pool_pre_ping": True, "echo": settings.debug}
    if settings.database_url.startswith(("postgresql+psycopg://", "postgresql://")):
        options.update(
            {
                "pool_size": DEFAULT_DATABASE_POOL_SIZE,
                "max_overflow": DEFAULT_DATABASE_MAX_OVERFLOW,
                "pool_timeout": DEFAULT_DATABASE_POOL_TIMEOUT_SECONDS,
                "pool_recycle": DEFAULT_DATABASE_POOL_RECYCLE_SECONDS,
                "connect_args": {"sslmode": "require"},
            }
        )
    elif settings.database_url.startswith("sqlite://"):
        options["connect_args"] = {"check_same_thread": False}
    try:
        return sqlalchemy_create_engine(settings.database_url, **options)
    except SQLAlchemyError as exc:
        raise DatabaseException("No fue posible crear el engine de base de datos.") from exc


class DatabaseManager:
    """Agrupa engine, fábrica de sesiones y scoped session en una sola dependencia."""

    def __init__(self, settings: Settings) -> None:
        self._engine = create_engine(settings)
        self._session_factory = sessionmaker(
            bind=self._engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )
        self._scoped_session = scoped_session(self._session_factory)

    @property
    def engine(self) -> Engine:
        """Engine SQLAlchemy compartido por el proceso."""
        return self._engine

    @property
    def SessionLocal(self) -> scoped_session[Session]:
        """Scoped Session compatible con operaciones sincronas de las capas futuras."""
        return self._scoped_session

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """Entrega una transacción y garantiza commit, rollback y cierre."""
        database_session = self._scoped_session()
        try:
            yield database_session
            database_session.commit()
        except SQLAlchemyError as exc:
            database_session.rollback()
            raise DatabaseException("La transacción de base de datos falló.") from exc
        finally:
            self._scoped_session.remove()

    def health_check(self) -> bool:
        """Comprueba conectividad sin exponer datos de la conexión."""
        try:
            with self._engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            return False


@lru_cache(maxsize=1)
def get_database_manager() -> DatabaseManager:
    """Retorna el administrador único de base de datos del proceso."""
    return DatabaseManager(get_settings())


def get_db() -> Generator[Session, None, None]:
    """Dependencia generadora de una sesión transaccional."""
    with get_database_manager().session() as database_session:
        yield database_session


def health_check() -> bool:
    """Punto único para verificaciones de salud de infraestructura."""
    return get_database_manager().health_check()
