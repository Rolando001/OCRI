"""Constantes de dominio transversales; no contienen lógica de negocio."""

from enum import StrEnum


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class UserRole(StrEnum):
    ADMINISTRATOR = "ADMINISTRADOR"
    COORDINATOR = "COORDINADOR"
    ANALYST = "ANALISTA"
    VIEWER = "CONSULTA"


class AgreementStatus(StrEnum):
    DRAFT = "BORRADOR"
    IN_REVIEW = "EN_REVISION"
    ACTIVE = "VIGENTE"
    EXPIRED = "VENCIDO"
    CANCELLED = "CANCELADO"


class Permission(StrEnum):
    USERS_READ = "usuarios:leer"
    USERS_WRITE = "usuarios:escribir"
    AGREEMENTS_READ = "convenios:leer"
    AGREEMENTS_WRITE = "convenios:escribir"
    REPORTS_READ = "reportes:leer"
    CONFIGURATION_MANAGE = "configuracion:gestionar"


class ModuleName(StrEnum):
    AUTHENTICATION = "autenticacion"
    USERS = "usuarios"
    ORGANIZATIONS = "organizaciones"
    AGREEMENTS = "convenios"
    WORKFLOWS = "workflows"
    REPORTS = "reportes"


class Message(StrEnum):
    INVALID_EMAIL = "El correo electrónico no es válido."
    INVALID_URL = "La URL no es válida."
    INVALID_UUID = "El identificador UUID no es válido."
    REQUIRED_TEXT = "Este campo es obligatorio."
    INVALID_LENGTH = "La longitud del valor no es válida."
    INVALID_TOKEN = "El token no es válido o ha expirado."
    INVALID_CREDENTIALS = "Las credenciales no son válidas."
    DATABASE_UNAVAILABLE = "No fue posible conectar con la base de datos."
    CONFIGURATION_INVALID = "La configuración del sistema no es válida."


PASSWORD_MINIMUM_LENGTH = 12
SECRET_MINIMUM_LENGTH = 32
DEFAULT_DATABASE_POOL_SIZE = 10
DEFAULT_DATABASE_MAX_OVERFLOW = 20
DEFAULT_DATABASE_POOL_TIMEOUT_SECONDS = 30
DEFAULT_DATABASE_POOL_RECYCLE_SECONDS = 1_800
JWT_SUBJECT_CLAIM = "sub"
JWT_ISSUED_AT_CLAIM = "iat"
JWT_EXPIRES_AT_CLAIM = "exp"
JWT_TYPE_CLAIM = "type"
ACCESS_TOKEN_TYPE = "access"
