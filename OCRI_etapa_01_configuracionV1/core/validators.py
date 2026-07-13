"""Validadores puros, reutilizables y sin dependencia de la interfaz."""

from __future__ import annotations

import re
from typing import Final
from urllib.parse import urlparse
from uuid import UUID

from config.constants import Message
from core.exceptions import ValidationException

EMAIL_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def validate_required_text(value: str, field_name: str) -> str:
    """Normaliza y exige texto no vacío."""
    normalized_value = value.strip() if isinstance(value, str) else ""
    if not normalized_value:
        raise ValidationException(f"{field_name}: {Message.REQUIRED_TEXT.value}")
    return normalized_value


def validate_length(value: str, field_name: str, minimum: int, maximum: int) -> str:
    """Valida el rango inclusivo de longitud de una cadena."""
    normalized_value = validate_required_text(value, field_name)
    if minimum < 0 or maximum < minimum or not minimum <= len(normalized_value) <= maximum:
        raise ValidationException(f"{field_name}: {Message.INVALID_LENGTH.value}")
    return normalized_value


def validate_email(value: str) -> str:
    """Valida y normaliza un correo electrónico para persistencia."""
    email = validate_length(value, "email", 3, 254).lower()
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValidationException(Message.INVALID_EMAIL.value)
    return email


def validate_url(value: str) -> str:
    """Acepta únicamente URL HTTP(S) absolutas."""
    url = validate_required_text(value, "url")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValidationException(Message.INVALID_URL.value)
    return url


def validate_uuid(value: str | UUID) -> UUID:
    """Convierte un identificador UUID o informa una validación inequívoca."""
    if isinstance(value, UUID):
        return value
    try:
        return UUID(validate_required_text(value, "uuid"))
    except (TypeError, ValueError) as exc:
        raise ValidationException(Message.INVALID_UUID.value) from exc
