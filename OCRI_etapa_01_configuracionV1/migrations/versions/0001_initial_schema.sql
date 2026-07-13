-- ===========================================================================
-- INSTALACIÓN DE BASE DE DATOS: OCRI_DATA_BASE V1.0
-- PROVEEDOR: SUPABASE
-- ENFOQUE: CORRECCIÓN DE ESQUEMAS DE EXTENSIONES PARA UUIDS
-- ===========================================================================

-- En Supabase, las extensiones se gestionan de forma segura en el esquema "extensions"
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA extensions;

-- ===========================================================================
-- 1. INFRAESTRUCTURA INSTITUCIONAL (UCV) Y SEGURIDAD (RBAC)
-- ===========================================================================

CREATE TABLE public.sedes_institucionales (
    id_sede_institucional UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_sede VARCHAR(100) UNIQUE NOT NULL,
    direccion VARCHAR(255),
    codigo_interno VARCHAR(20),
    activa BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.roles_sistema (
    id_rol UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_rol VARCHAR(50) UNIQUE NOT NULL,
    descripcion TEXT,
    permisos_config JSONB NOT NULL,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.usuarios_sistema (
    id_usuario UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nombre_completo VARCHAR(200) NOT NULL,
    id_rol UUID NOT NULL REFERENCES public.roles_sistema(id_rol) ON DELETE RESTRICT,
    id_sede_anfitriona UUID NOT NULL REFERENCES public.sedes_institucionales(id_sede_institucional) ON DELETE RESTRICT,
    estado VARCHAR(20) DEFAULT 'ACTIVO' CHECK (estado IN ('ACTIVO', 'INACTIVO', 'SUSPENDIDO')),
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================================
-- 2. ENTORNO UNIFICADO DE ORGANIZACIONES (ABSTRACCIÓN DE EMPRESAS Y UNIVERSIDADES)
-- ===========================================================================

CREATE TABLE public.tipos_organizacion (
    id_tipo_organizacion UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_tipo VARCHAR(50) UNIQUE NOT NULL,
    descripcion TEXT
);

CREATE TABLE public.organizaciones (
    id_organizacion UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_tipo_organizacion UUID NOT NULL REFERENCES public.tipos_organizacion(id_tipo_organizacion) ON DELETE RESTRICT,
    identificador_fiscal VARCHAR(20) UNIQUE,
    razon_social VARCHAR(255) NOT NULL,
    nombre_comercial VARCHAR(255),
    codigo_modular_minedu VARCHAR(50),
    sitio_web VARCHAR(150),
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.sedes_organizacion (
    id_sede_organizacion UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_organizacion UUID NOT NULL REFERENCES public.organizaciones(id_organizacion) ON DELETE CASCADE,
    nombre_sucursal VARCHAR(150) NOT NULL,
    direccion_fisica TEXT NOT NULL,
    ciudad VARCHAR(100),
    pais VARCHAR(100) DEFAULT 'Perú',
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.contactos_organizacion (
    id_contacto UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_organizacion UUID NOT NULL REFERENCES public.organizaciones(id_organizacion) ON DELETE CASCADE,
    id_sede_especifica UUID REFERENCES public.sedes_organizacion(id_sede_organizacion) ON DELETE SET NULL,
    nombre_completo VARCHAR(200) NOT NULL,
    cargo VARCHAR(100),
    correo VARCHAR(150) NOT NULL,
    telefono VARCHAR(50),
    es_representante_legal BOOLEAN DEFAULT FALSE,
    es_contacto_operativo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================================
-- 3. MOTOR DE WORKFLOW CONFIGURABLE (FLUJOS DINÁMICOS)
-- ===========================================================================

CREATE TABLE public.workflows (
    id_workflow UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_workflow VARCHAR(100) UNIQUE NOT NULL,
    descripcion TEXT,
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.pasos_workflow (
    id_paso UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_workflow UUID NOT NULL REFERENCES public.workflows(id_workflow) ON DELETE CASCADE,
    numero_orden INT NOT NULL,
    nombre_paso VARCHAR(100) NOT NULL,
    id_rol_autorizado UUID NOT NULL REFERENCES public.roles_sistema(id_rol) ON DELETE RESTRICT,
    dias_maximos_atencion INT DEFAULT 5,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_workflow_paso UNIQUE(id_workflow, numero_orden)
);

-- ===========================================================================
-- 4. CAPA CORE CENTRAL: CONVENIOS Y SU HISTORIAL DE VERSIONES
-- ===========================================================================

CREATE TABLE public.convenios (
    id_convenio UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    codigo_sistema VARCHAR(50) UNIQUE NOT NULL,
    id_organizacion UUID NOT NULL REFERENCES public.organizaciones(id_organizacion) ON DELETE RESTRICT,
    id_workflow_asignado UUID NOT NULL REFERENCES public.workflows(id_workflow) ON DELETE RESTRICT,
    id_sede_institucional_gestora UUID NOT NULL REFERENCES public.sedes_institucionales(id_sede_institucional) ON DELETE RESTRICT,
    objeto VARCHAR(50) NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    ambito VARCHAR(50) NOT NULL,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.historial_versiones_convenio (
    id_version UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_convenio UUID NOT NULL REFERENCES public.convenios(id_convenio) ON DELETE CASCADE,
    version_numero INT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    tipo_renovacion VARCHAR(50) DEFAULT 'NUEVO CONVENIO',
    fecha_suscripcion DATE,
    observaciones TEXT,
    carpeta_repositorio_url VARCHAR(255),
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_convenio_version UNIQUE(id_convenio, version_numero)
);

-- ===========================================================================
-- 5. CAPA CURRICULAR (COBERTURA ACADÉMICA MULTI-CARRERA)
-- ===========================================================================

CREATE TABLE public.carreras_profesionales (
    id_carrera UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_carrera VARCHAR(150) UNIQUE NOT NULL,
    facultad VARCHAR(100) NOT NULL,
    activa BOOLEAN DEFAULT TRUE
);

CREATE TABLE public.convenio_carreras (
    id_convenio_carrera UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_convenio UUID NOT NULL REFERENCES public.convenios(id_convenio) ON DELETE CASCADE,
    id_carrera UUID NOT NULL REFERENCES public.carreras_profesionales(id_carrera) ON DELETE CASCADE,
    aplica BOOLEAN DEFAULT TRUE,
    CONSTRAINT uq_conv_carrera UNIQUE(id_convenio, id_carrera)
);

-- ===========================================================================
-- 6. GESTIÓN DOCUMENTAL CATALOGADA Y PREPARACIÓN PARA FIRMAS ELECTRÓNICAS
-- ===========================================================================

CREATE TABLE public.tipos_documento (
    id_tipo_documento UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    nombre_documento VARCHAR(100) UNIQUE NOT NULL,
    descripcion TEXT,
    es_obligatorio_defecto BOOLEAN DEFAULT FALSE
);

CREATE TABLE public.expedientes_digitales (
    id_expediente_doc UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_convenio UUID NOT NULL REFERENCES public.convenios(id_convenio) ON DELETE CASCADE,
    id_tipo_documento UUID NOT NULL REFERENCES public.tipos_documento(id_tipo_documento) ON DELETE RESTRICT,
    documento_url VARCHAR(255),
    estado_verificacion VARCHAR(30) DEFAULT 'PENDIENTE' CHECK (estado_verificacion IN ('PENDIENTE', 'APROBADO', 'OBSERVADO')),
    identificador_externo_firma VARCHAR(150),
    proveedor_firma VARCHAR(50),
    hash_verificacion_integridad VARCHAR(64),
    actualizado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================================
-- 7. SEGUIMIENTO DE TRÁMITES Y CONTROL DE TRANSICIONES
-- ===========================================================================

CREATE TABLE public.tramites_convenio (
    id_tramite UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_convenio UUID NOT NULL REFERENCES public.convenios(id_convenio) ON DELETE CASCADE,
    id_paso_actual UUID NOT NULL REFERENCES public.pasos_workflow(id_paso) ON DELETE RESTRICT,
    estado_tramite VARCHAR(30) DEFAULT 'EN_PROCESO' CHECK (estado_tramite IN ('EN_PROCESO', 'OBSERVADO', 'COMPLETADO', 'RECHAZADO')),
    fecha_ingreso_paso TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE public.historial_transiciones_workflow (
    id_transicion UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_tramite UUID NOT NULL REFERENCES public.tramites_convenio(id_tramite) ON DELETE CASCADE,
    id_paso_origen UUID REFERENCES public.pasos_workflow(id_paso) ON DELETE RESTRICT,
    id_paso_destino UUID REFERENCES public.pasos_workflow(id_paso) ON DELETE RESTRICT,
    id_usuario_operador UUID NOT NULL REFERENCES public.usuarios_sistema(id_usuario) ON DELETE RESTRICT,
    comentario_accion TEXT,
    fecha_ejecucion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================================
-- 8. INTEGRACIONES EXTERNAS (GOOGLE WORKSPACE / MICROSOFT 365) Y AGENDA
-- ===========================================================================

CREATE TABLE public.reuniones_agenda (
    id_reunion UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_organizacion UUID NOT NULL REFERENCES public.organizaciones(id_organizacion) ON DELETE CASCADE,
    id_convenio UUID REFERENCES public.convenios(id_convenio) ON DELETE SET NULL,
    titulo VARCHAR(200) NOT NULL,
    fecha_hora_inicio TIMESTAMP WITH TIME ZONE NOT NULL,
    fecha_hora_fin TIMESTAMP WITH TIME ZONE NOT NULL,
    modalidad VARCHAR(30) DEFAULT 'VIRTUAL',
    google_calendar_event_id VARCHAR(255),
    microsoft_outlook_event_id VARCHAR(255),
    link_videoconferencia VARCHAR(255),
    id_organizador_ucv UUID NOT NULL REFERENCES public.usuarios_sistema(id_usuario) ON DELETE RESTRICT,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================================
-- 9. CONTROL DE ALERTAS Y COLAS DE NOTIFICACIÓN
-- ===========================================================================

CREATE TABLE public.reglas_alertas_notificacion (
    id_regla UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    dias_previos_vencimiento INT UNIQUE NOT NULL,
    plantilla_asunto VARCHAR(200) NOT NULL,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE public.cola_alertas_despachadas (
    id_alerta_despacho UUID PRIMARY KEY DEFAULT extensions.uuid_generate_v4(),
    id_convenio UUID NOT NULL REFERENCES public.convenios(id_convenio) ON DELETE CASCADE,
    id_version_evaluada UUID NOT NULL REFERENCES public.historial_versiones_convenio(id_version) ON DELETE CASCADE,
    id_regla_aplicada UUID NOT NULL REFERENCES public.reglas_alertas_notificacion(id_regla) ON DELETE RESTRICT,
    fecha_envio TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    destinatarios_correos TEXT NOT NULL,
    estado_envio VARCHAR(20) DEFAULT 'EXITOSO'
);

-- ===========================================================================
-- 10. CAPA DE SEGURIDAD OPERATIVA Y MONITOREO DE DATOS (AUDITORÍA PARTICIONADA)
-- ===========================================================================

CREATE TABLE public.logs_sistema (
    id_log BIGSERIAL,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nivel VARCHAR(20) NOT NULL,
    modulo VARCHAR(100) NOT NULL,
    funcion VARCHAR(100) NOT NULL,
    mensaje TEXT NOT NULL,
    correo_operador VARCHAR(150),
    PRIMARY KEY (id_log, timestamp)
) PARTITION BY RANGE (timestamp);

CREATE TABLE public.auditoria_datos (
    id_auditoria UUID,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_entidad_afectada VARCHAR(50) NOT NULL,
    campo_modificado VARCHAR(100) NOT NULL,
    valor_anterior TEXT,
    valor_nuevo TEXT,
    correo_operador VARCHAR(150) NOT NULL,
    modulo_origen VARCHAR(100) NOT NULL,
    PRIMARY KEY (id_auditoria, timestamp)
) PARTITION BY RANGE (timestamp);

-- Crear particiones para el año actual y siguiente
CREATE TABLE public.logs_sistema_2026 PARTITION OF public.logs_sistema
    FOR VALUES FROM ('2026-01-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');

CREATE TABLE public.auditoria_datos_2026 PARTITION OF public.auditoria_datos
    FOR VALUES FROM ('2026-01-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');

-- Crear particiones para años futuros (opcional, se pueden crear dinámicamente)
-- CREATE TABLE public.logs_sistema_2027 PARTITION OF public.logs_sistema
--     FOR VALUES FROM ('2027-01-01 00:00:00+00') TO ('2028-01-01 00:00:00+00');

-- ===========================================================================
-- 11. INFRAESTRUCTURA DE CONSULTA PARA DASHBOARDS (POWER BI INTEGRATION)
-- ===========================================================================

-- Índices para rendimiento
CREATE INDEX idx_convenios_codigo_sistema ON public.convenios(codigo_sistema);
CREATE INDEX idx_versiones_fecha_fin_vencimiento ON public.historial_versiones_convenio(fecha_fin);
CREATE INDEX idx_organizacion_identificador ON public.organizaciones(identificador_fiscal);
CREATE INDEX idx_usuarios_email ON public.usuarios_sistema(email);
CREATE INDEX idx_tramites_estado ON public.tramites_convenio(estado_tramite);
CREATE INDEX idx_reuniones_fecha ON public.reuniones_agenda(fecha_hora_inicio);

-- Vista optimizada para dashboards
CREATE OR REPLACE VIEW public.v_dashboard_powerbi_convenios AS
SELECT
    c.id_convenio,
    c.codigo_sistema,
    o.razon_social AS organizacion,
    t_org.nombre_tipo AS tipo_organizacion,
    s_inst.nombre_sede AS sede_ucv_gestora,
    c.objeto,
    c.tipo,
    c.ambito,
    hv.version_numero AS numero_adendas,
    hv.fecha_inicio,
    hv.fecha_fin,
    CASE
        WHEN hv.fecha_fin < CURRENT_DATE THEN 'VENCIDO'
        WHEN hv.fecha_fin BETWEEN CURRENT_DATE AND (CURRENT_DATE + 90) THEN 'POR VENCER (< 90 DIAS)'
        ELSE 'VIGENTE'
    END AS estado_vigencia,
    tc.estado_tramite AS situacion_paso_workflow,
    pw.nombre_paso AS paso_actual_tramite
FROM public.convenios c
JOIN public.organizaciones o ON c.id_organizacion = o.id_organizacion
JOIN public.tipos_organizacion t_org ON o.id_tipo_organizacion = t_org.id_tipo_organizacion
JOIN public.sedes_institucionales s_inst ON c.id_sede_institucional_gestora = s_inst.id_sede_institucional
JOIN public.historial_versiones_convenio hv ON hv.id_convenio = c.id_convenio
    AND hv.version_numero = (
        SELECT MAX(version_numero)
        FROM public.historial_versiones_convenio
        WHERE id_convenio = c.id_convenio
    )
LEFT JOIN public.tramites_convenio tc ON tc.id_convenio = c.id_convenio
LEFT JOIN public.pasos_workflow pw ON tc.id_paso_actual = pw.id_paso;