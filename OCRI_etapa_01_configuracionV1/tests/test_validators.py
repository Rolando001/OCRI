"""Pruebas unitarias sin base de datos para las validaciones compartidas."""

from __future__ import annotations

import unittest
from uuid import uuid4

from core.exceptions import ValidationException
from core.validators import validate_email, validate_uuid


class ValidatorTests(unittest.TestCase):
    """Verifica contratos estables para futuras capas."""

    def test_validate_email_normalizes_case(self) -> None:
        self.assertEqual(validate_email("  Usuario@UCV.EDU.PE "), "usuario@ucv.edu.pe")

    def test_validate_email_rejects_invalid_value(self) -> None:
        with self.assertRaises(ValidationException):
            validate_email("correo-invalido")

    def test_validate_uuid_accepts_uuid_instance_and_string(self) -> None:
        identifier = uuid4()
        self.assertEqual(validate_uuid(identifier), identifier)
        self.assertEqual(validate_uuid(str(identifier)), identifier)


if __name__ == "__main__":
    unittest.main()
