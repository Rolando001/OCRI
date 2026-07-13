from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from config.settings import get_settings
from database.metadata import target_metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def include_object(object_, name, type_, reflected, compare_to):
    partitions = {"logs_sistema_2026", "logs_sistema_2027", "auditoria_datos_2026", "auditoria_datos_2027"}
    return not (type_ == "table" and name in partitions)


def run_migrations_offline() -> None:
    settings = get_settings()
    context.configure(url=settings.database_url, target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "pyformat"}, compare_type=True, compare_server_default=True, include_schemas=True, include_object=include_object)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    settings = get_settings()
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = settings.database_url
    connectable = engine_from_config(configuration, prefix="sqlalchemy.", poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True, compare_server_default=True, include_schemas=True, include_object=include_object)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
