"""Esquema inicial OCRI, ejecutado desde el SQL fuente versionado junto a esta migración."""

from pathlib import Path

from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(Path(__file__).with_name("0001_initial_schema.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS public.v_dashboard_powerbi_convenios")
    op.execute("DROP TABLE IF EXISTS public.auditoria_datos CASCADE")
    op.execute("DROP TABLE IF EXISTS public.logs_sistema CASCADE")
    tables = ("cola_alertas_despachadas", "reglas_alertas_notificacion", "reuniones_agenda", "historial_transiciones_workflow", "tramites_convenio", "expedientes_digitales", "tipos_documento", "convenio_carreras", "carreras_profesionales", "historial_versiones_convenio", "convenios", "pasos_workflow", "workflows", "contactos_organizacion", "sedes_organizacion", "organizaciones", "tipos_organizacion", "usuarios_sistema", "roles_sistema", "sedes_institucionales")
    for table in tables:
        op.execute(f"DROP TABLE IF EXISTS public.{table} CASCADE")
