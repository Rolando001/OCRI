# OCRI — Etapa 1: infraestructura de configuración

Esta etapa conserva la estructura de capas acordada y desarrolla únicamente los módulos transversales de configuración. No incluye interfaz Streamlit, controladores, servicios, repositorios, CRUD ni modelos de negocio.

## Archivos entregados

| Archivo | Motivo, responsabilidad e integración | Aporte para producción |
|---|---|---|
| `config/__init__.py` | Define el paquete sin cargar infraestructura al importar constantes. | Evita dependencias ocultas y arranques innecesarios. |
| `config/settings.py` | Carga y valida variables de `.env` mediante Pydantic Settings; `get_settings()` se memoriza por proceso. | Evita secretos en código, valores inválidos y configuraciones inseguras en producción. |
| `config/database.py` | Crea el engine, `SessionLocal` scoped, `Base`, contexto transaccional y health check de SQLAlchemy. | Centraliza pool, rollback, cierre de sesiones y conectividad PostgreSQL/Supabase. |
| `config/security.py` | Encapsula bcrypt y JWT, ambos alimentados por `Settings`. | Previene hash manual, tokens sin expiración y secretos duplicados. |
| `config/logging.py` | Configura Loguru para consola y archivo rotativo. | Logs estructurados, rotación y ausencia de diagnósticos que filtren secretos. |
| `config/constants.py` | Reúne roles, estados, permisos, módulos, mensajes y límites técnicos. | Elimina literales repetidos para las capas posteriores. |
| `core/exceptions.py` | Define errores por capa sin depender de UI o infraestructura concreta. | Permite manejar fallos de forma consistente sin revelar detalles sensibles. |
| `core/dependencies.py` | Provee fábricas únicas de settings, logger, seguridad y base de datos. | Evita acoplamiento y duplicación al construir controladores y servicios futuros. |
| `core/validators.py` | Implementa validaciones puras de correo, URL, UUID, texto y longitudes. | Contratos reutilizables y testeables antes de persistir datos. |
| `.env.example` | Enumera todas las variables requeridas sin valores reales. | Facilita despliegues seguros y reproducibles. |
| `.gitignore` | Excluye secretos, logs, caches y entornos locales. | Reduce riesgos de filtración y artefactos no reproducibles. |
| `requirements.txt` | Declara solo la infraestructura de esta etapa, compatible con Python 3.13. | Dependencias acotadas para configuración, seguridad, datos, logs y migraciones. |
| `app.py` | Arranque técnico que valida configuración, logging y salud de la base de datos; no crea UI. | Falla tempranamente cuando la infraestructura no está disponible. |
| `tests/test_validators.py` | Verifica validadores sin requerir base de datos. | Primera red de seguridad para evolución por etapas. |

## Uso de la configuración

1. Copie `.env.example` como `.env` y reemplace los valores marcados, usando la cadena PostgreSQL de Supabase.
2. Instale dependencias con `python -m pip install -r requirements.txt` usando Python 3.13.
3. Ejecute `python -m unittest discover -s tests -v`.
4. Ejecute `python app.py` únicamente para validar la configuración y conectividad. La interfaz llegará en una etapa posterior.

## Criterios verificados

- No se incluyen credenciales ni URL privada de Supabase en el código.
- La configuración proviene de variables de entorno y existe una sola ruta pública para obtenerla.
- SQLAlchemy queda preparado para PostgreSQL/Supabase con pool, pre-ping, SSL y transacciones.
- Las futuras capas consumirán `core.dependencies` en vez de crear configuración, sesiones o servicios de seguridad propios.
