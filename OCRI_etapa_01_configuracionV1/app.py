"""Punto de arranque técnico de la etapa de configuración; no contiene interfaz ni reglas de negocio."""

from config.database import health_check
from core.dependencies import get_application_settings, get_logger
from core.exceptions import DatabaseException


def main() -> None:
    """Valida configuración, inicializa logging y verifica la infraestructura de datos."""
    settings = get_application_settings()
    logger = get_logger()
    if not health_check():
        logger.critical("database_health_check_failed")
        raise DatabaseException("La conexión de base de datos no superó la verificación de salud.")
    logger.info("configuration_bootstrap_completed", application=settings.app_name, environment=settings.environment.value)


if __name__ == "__main__":
    main()
