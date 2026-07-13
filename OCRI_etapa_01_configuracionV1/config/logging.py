"""Configuración centralizada de logs estructurados para consola y archivo."""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import Logger, logger

from config.settings import Settings


def configure_logging(settings: Settings) -> Logger:
    """Configura Loguru una vez por proceso sin imprimir ni registrar secretos."""
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger.remove()
    logger.add(
        sys.stderr,
        level=settings.log_level,
        format="{time:YYYY-MM-DDTHH:mm:ss.SSSZZ} | {level} | {name}:{function}:{line} | {message}",
        backtrace=settings.debug,
        diagnose=False,
    )
    logger.add(
        log_path,
        level=settings.log_level,
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        enqueue=True,
        backtrace=False,
        diagnose=False,
    )
    return logger.bind(application=settings.app_name, environment=settings.environment.value)
