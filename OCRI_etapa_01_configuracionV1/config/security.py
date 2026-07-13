"""Primitivas de seguridad para contraseñas y tokens JWT."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

import bcrypt
import jwt

from config.constants import (
    ACCESS_TOKEN_TYPE,
    JWT_EXPIRES_AT_CLAIM,
    JWT_ISSUED_AT_CLAIM,
    JWT_SUBJECT_CLAIM,
    JWT_TYPE_CLAIM,
    Message,
    PASSWORD_MINIMUM_LENGTH,
)
from config.settings import Settings
from core.exceptions import AuthenticationException, ValidationException


class PasswordHasher:
    """Encapsula bcrypt para evitar implementar criptografía manualmente."""

    def hash(self, password: str) -> str:
        self._validate_password(password)
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except (TypeError, ValueError):
            return False

    @staticmethod
    def _validate_password(password: str) -> None:
        has_required_characters = (
            len(password) >= PASSWORD_MINIMUM_LENGTH
            and any(character.islower() for character in password)
            and any(character.isupper() for character in password)
            and any(character.isdigit() for character in password)
            and any(not character.isalnum() for character in password)
        )
        if not has_required_characters:
            raise ValidationException("La contraseña no cumple la política de seguridad.")


class TokenService:
    """Genera y valida JWT de acceso con algoritmo y duración centralizados."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def create_access_token(self, subject: str, claims: Mapping[str, Any] | None = None) -> str:
        now = datetime.now(timezone.utc)
        payload: dict[str, Any] = {
            JWT_SUBJECT_CLAIM: subject,
            JWT_TYPE_CLAIM: ACCESS_TOKEN_TYPE,
            JWT_ISSUED_AT_CLAIM: now,
            JWT_EXPIRES_AT_CLAIM: now + timedelta(minutes=self._settings.jwt_expire_minutes),
        }
        if claims:
            payload.update(claims)
        return jwt.encode(payload, self._settings.jwt_secret.get_secret_value(), algorithm=self._settings.jwt_algorithm)

    def decode_access_token(self, token: str) -> dict[str, Any]:
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret.get_secret_value(),
                algorithms=[self._settings.jwt_algorithm],
                options={"require": [JWT_SUBJECT_CLAIM, JWT_EXPIRES_AT_CLAIM, JWT_TYPE_CLAIM]},
            )
        except jwt.PyJWTError as exc:
            raise AuthenticationException(Message.INVALID_TOKEN.value) from exc
        if payload.get(JWT_TYPE_CLAIM) != ACCESS_TOKEN_TYPE:
            raise AuthenticationException(Message.INVALID_TOKEN.value)
        return payload
