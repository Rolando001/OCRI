"""Unidad de trabajo transaccional sin lógica de negocio."""

from database.session import transactional_session

__all__ = ["transactional_session"]
