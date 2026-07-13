"""Engine y sesiones SQLAlchemy sincronas reutilizando Settings centralizado."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import get_settings
from core.exceptions import DatabaseException


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Crea un único engine por proceso; SSL se aplica únicamente a PostgreSQL."""
    settings = get_settings()
    options: dict[str, object] = {"pool_pre_ping": True, "echo": settings.debug}
    if settings.database_url.startswith(("postgresql+psycopg://", "postgresql://")):
        options.update({"pool_size": 10, "max_overflow": 20, "pool_timeout": 30, "pool_recycle": 1800, "connect_args": {"sslmode": "require"}})
    elif settings.database_url.startswith("sqlite://"):
        options["connect_args"] = {"check_same_thread": False}
    try:
        return create_engine(settings.database_url, **options)
    except Exception as exc:
        raise DatabaseException("No se pudo crear el engine SQLAlchemy.") from exc


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Devuelve la fábrica única de sesiones sin conexiones abiertas globalmente."""
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, expire_on_commit=False)


@contextmanager
def transactional_session() -> Generator[Session, None, None]:
    """Gestiona commit, rollback y cierre de una unidad de trabajo."""
    session = get_session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """Dependencia generadora para repositorios y servicios posteriores."""
    with transactional_session() as session:
        yield session
