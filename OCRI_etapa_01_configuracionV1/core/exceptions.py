"""Excepciones tipadas para traducir fallos entre capas sin filtrar detalles sensibles."""


class OCRIException(Exception):
    """Excepción base de la aplicación."""


class ConfigurationException(OCRIException):
    """La configuración requerida está ausente, es insegura o es inconsistente."""


class DatabaseException(OCRIException):
    """Ocurrió un error de infraestructura de base de datos."""


class AuthenticationException(OCRIException):
    """La identidad del solicitante no pudo validarse."""


class AuthorizationException(OCRIException):
    """El solicitante autenticado no posee el permiso requerido."""


class ValidationException(OCRIException):
    """Los datos de entrada no satisfacen una regla reutilizable."""


class RepositoryException(OCRIException):
    """Un repositorio no pudo completar una operación de persistencia."""


class BusinessException(OCRIException):
    """Una regla de negocio impidió completar la operación solicitada."""
