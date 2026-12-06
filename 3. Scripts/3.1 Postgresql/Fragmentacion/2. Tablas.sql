-- ============================================================================
-- 2. TABLAS DEL MODELO RELACIONAL TRANSACCIONAL CON PARTICIONAMIENTO (POSTGRESQL 16)
-- Total de entidades lógicas PostgreSQL: 16 tablas + 6 particiones físicas
-- ============================================================================

\c facturafacil_postgres;

-- Tabla 1: Empresa Emisora (Multi-tenant SaaS)
CREATE TABLE IF NOT EXISTS empresa_emisora (
    id_tenant SERIAL PRIMARY KEY,
    ruc VARCHAR(11) NOT NULL UNIQUE CHECK (ruc ~ '^(10|15|17|20)[0-9]{9}$'),
    razon_social VARCHAR(150) NOT NULL,
    nombre_comercial VARCHAR(150),
    direccion_fiscal TEXT NOT NULL,
    ubigeo VARCHAR(6) NOT NULL,
    usuario_sol VARCHAR(20) NOT NULL,
    clave_sol VARCHAR(50) NOT NULL,
    certificado_digital_path VARCHAR(255),
    estado_contribuyente VARCHAR(20) DEFAULT 'ACTIVO',
    condicion_domicilio VARCHAR(20) DEFAULT 'HABIDO',
    fecha_afiliacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla 2: Cliente Receptor
CREATE TABLE IF NOT EXISTS cliente_receptor (
    id_cliente SERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    tipo_documento VARCHAR(1) NOT NULL CHECK (tipo_documento IN ('1', '6', '4', '7')),
    numero_documento VARCHAR(15) NOT NULL,
    razon_social_nombres VARCHAR(150) NOT NULL,
    direccion VARCHAR(255),
    email_notificacion VARCHAR(100),
    telefono VARCHAR(20),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_tenant_cliente UNIQUE (id_tenant, tipo_documento, numero_documento)
);

-- Tabla 3: Tabla Madre Particionada de Comprobantes de Pago
CREATE TABLE IF NOT EXISTS comprobante_pago (
    id_comprobante BIGSERIAL,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    id_cliente INT NOT NULL REFERENCES cliente_receptor(id_cliente) ON DELETE RESTRICT,
    tipo_comprobante VARCHAR(2) NOT NULL CHECK (tipo_comprobante IN ('01', '03', '07', '08')),
    serie VARCHAR(4) NOT NULL,
    correlativo INT NOT NULL CHECK (correlativo > 0),
    fecha_emision DATE NOT NULL,
    hora_emision TIME NOT NULL DEFAULT CURRENT_TIME,
    moneda VARCHAR(3) DEFAULT 'PEN',
    total_gravado NUMERIC(12,2) DEFAULT 0.00 CHECK (total_gravado >= 0),
    total_inafecto NUMERIC(12,2) DEFAULT 0.00 CHECK (total_inafecto >= 0),
    total_exonerado NUMERIC(12,2) DEFAULT 0.00 CHECK (total_exonerado >= 0),
    total_igv NUMERIC(12,2) DEFAULT 0.00 CHECK (total_igv >= 0),
    total_icbper NUMERIC(8,2) DEFAULT 0.00 CHECK (total_icbper >= 0),
    total_venta NUMERIC(12,2) NOT NULL CHECK (total_venta >= 0),
    estado_sunat VARCHAR(20) DEFAULT 'PENDIENTE' CHECK (estado_sunat IN ('PENDIENTE', 'ACEPTADO', 'RECHAZADO', 'ANULADO')),
    hash_cpe VARCHAR(64),
    PRIMARY KEY (id_comprobante, fecha_emision)
) PARTITION BY RANGE (fecha_emision);

-- Particiones por Rango Mensual (Fragmentación Horizontal)
CREATE TABLE IF NOT EXISTS comprobante_pago_2026_01 PARTITION OF comprobante_pago
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');

CREATE TABLE IF NOT EXISTS comprobante_pago_2026_02 PARTITION OF comprobante_pago
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

CREATE TABLE IF NOT EXISTS comprobante_pago_2026_03 PARTITION OF comprobante_pago
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');

CREATE TABLE IF NOT EXISTS comprobante_pago_2026_11 PARTITION OF comprobante_pago
    FOR VALUES FROM ('2026-11-01') TO ('2026-12-01');

CREATE TABLE IF NOT EXISTS comprobante_pago_2026_12 PARTITION OF comprobante_pago
    FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');

CREATE TABLE IF NOT EXISTS comprobante_pago_default PARTITION OF comprobante_pago DEFAULT;

-- Tabla 4: Detalle de Comprobante
CREATE TABLE IF NOT EXISTS detalle_comprobante (
    id_detalle BIGSERIAL PRIMARY KEY,
    id_comprobante BIGINT NOT NULL,
    fecha_emision DATE NOT NULL,
    numero_orden INT NOT NULL,
    codigo_sku VARCHAR(30) NOT NULL,
    descripcion_producto VARCHAR(255) NOT NULL,
    unidad_medida VARCHAR(3) DEFAULT 'NIU',
    cantidad NUMERIC(10,3) NOT NULL CHECK (cantidad > 0),
    valor_unitario NUMERIC(12,4) NOT NULL CHECK (valor_unitario >= 0),
    precio_unitario NUMERIC(12,4) NOT NULL CHECK (precio_unitario >= 0),
    subtotal_gravado NUMERIC(12,2) NOT NULL,
    igv_item NUMERIC(12,2) NOT NULL,
    total_item NUMERIC(12,2) NOT NULL,
    CONSTRAINT fk_detalle_cpe FOREIGN KEY (id_comprobante, fecha_emision)
        REFERENCES comprobante_pago (id_comprobante, fecha_emision) ON DELETE CASCADE
);

-- Tabla 5: Sucursal Fiscal / Establecimientos Anexos SUNAT
CREATE TABLE IF NOT EXISTS sucursal_fiscal (
    id_sucursal SERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    codigo_establecimiento VARCHAR(4) NOT NULL DEFAULT '0000',
    nombre_sucursal VARCHAR(100) NOT NULL,
    direccion VARCHAR(255) NOT NULL,
    ubigeo VARCHAR(6) NOT NULL,
    estado VARCHAR(15) DEFAULT 'ACTIVO',
    CONSTRAINT uq_tenant_establecimiento UNIQUE (id_tenant, codigo_establecimiento)
);

-- Tabla 6: Series y Correlativos Fiscales por Tipo CPE
CREATE TABLE IF NOT EXISTS serie_correlativo (
    id_serie SERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    id_sucursal INT NOT NULL REFERENCES sucursal_fiscal(id_sucursal) ON DELETE RESTRICT,
    tipo_comprobante VARCHAR(2) NOT NULL CHECK (tipo_comprobante IN ('01', '03', '07', '08', '09')),
    serie VARCHAR(4) NOT NULL,
    ultimo_correlativo INT NOT NULL DEFAULT 0 CHECK (ultimo_correlativo >= 0),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT uq_tenant_tipo_serie UNIQUE (id_tenant, tipo_comprobante, serie)
);

-- Tabla 7: Catálogo Oficial de Tributos SUNAT (Catálogo N° 05)
CREATE TABLE IF NOT EXISTS catalogo_tributos_sunat (
    codigo_tributo VARCHAR(4) PRIMARY KEY,
    nombre_tributo VARCHAR(50) NOT NULL,
    codigo_internacional VARCHAR(4) NOT NULL,
    porcentaje NUMERIC(5,2) NOT NULL DEFAULT 0.00,
    afectacion_igv_default VARCHAR(2) NOT NULL,
    activo BOOLEAN DEFAULT TRUE
);

-- Tabla 8: Catálogo Unidades de Medida UNECE (Catálogo N° 03)
CREATE TABLE IF NOT EXISTS unidad_medida_sunat (
    codigo_um VARCHAR(3) PRIMARY KEY,
    descripcion VARCHAR(80) NOT NULL,
    equivalente_unece VARCHAR(10) NOT NULL,
    activo BOOLEAN DEFAULT TRUE
);

-- Tabla 9: Notas de Crédito y Débito Electrónicas (Tipos 07 / 08)
CREATE TABLE IF NOT EXISTS nota_credito_debito (
    id_nota BIGSERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    tipo_nota VARCHAR(2) NOT NULL CHECK (tipo_nota IN ('07', '08')),
    serie VARCHAR(4) NOT NULL,
    correlativo INT NOT NULL CHECK (correlativo > 0),
    id_cpe_referencia BIGINT NOT NULL,
    fecha_cpe_referencia DATE NOT NULL,
    codigo_motivo VARCHAR(2) NOT NULL,
    sustento VARCHAR(250) NOT NULL,
    total_nota NUMERIC(12,2) NOT NULL CHECK (total_nota >= 0),
    fecha_emision DATE NOT NULL,
    estado_sunat VARCHAR(20) DEFAULT 'ACEPTADO',
    CONSTRAINT fk_nota_cpe_ref FOREIGN KEY (id_cpe_referencia, fecha_cpe_referencia)
        REFERENCES comprobante_pago (id_comprobante, fecha_emision)
);

-- Tabla 10: Guías de Remisión Electrónica Remitente (Tipo 09)
CREATE TABLE IF NOT EXISTS guia_remision_remitente (
    id_guia BIGSERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    id_cliente INT NOT NULL REFERENCES cliente_receptor(id_cliente) ON DELETE RESTRICT,
    serie_guia VARCHAR(4) NOT NULL,
    correlativo_guia INT NOT NULL CHECK (correlativo_guia > 0),
    fecha_emision DATE NOT NULL,
    fecha_inicio_traslado DATE NOT NULL,
    modalidad_transporte VARCHAR(2) NOT NULL CHECK (modalidad_transporte IN ('01', '02')),
    placa_vehiculo VARCHAR(10) NOT NULL,
    licencia_conductor VARCHAR(15) NOT NULL,
    ubigeo_partida VARCHAR(6) NOT NULL,
    ubigeo_llegada VARCHAR(6) NOT NULL,
    peso_bruto_kg NUMERIC(10,2) NOT NULL CHECK (peso_bruto_kg > 0),
    estado_sunat VARCHAR(20) DEFAULT 'ACEPTADO'
);

-- Tabla 11: Detalle de Bienes Trasladados en Guía de Remisión
CREATE TABLE IF NOT EXISTS detalle_guia_remision (
    id_det_guia BIGSERIAL PRIMARY KEY,
    id_guia BIGINT NOT NULL REFERENCES guia_remision_remitente(id_guia) ON DELETE CASCADE,
    codigo_sku VARCHAR(30) NOT NULL,
    descripcion_bien VARCHAR(200) NOT NULL,
    unidad_medida VARCHAR(3) NOT NULL REFERENCES unidad_medida_sunat(codigo_um),
    cantidad NUMERIC(10,3) NOT NULL CHECK (cantidad > 0)
);

-- Tabla 12: Medios de Pago y Conciliación de Cobro por CPE
CREATE TABLE IF NOT EXISTS medio_pago_transaccion (
    id_pago BIGSERIAL PRIMARY KEY,
    id_comprobante BIGINT NOT NULL,
    fecha_emision DATE NOT NULL,
    metodo_pago VARCHAR(20) NOT NULL CHECK (metodo_pago IN ('EFECTIVO', 'YAPE', 'PLIN', 'TRANSFERENCIA', 'TARJETA')),
    referencia_operacion VARCHAR(40),
    monto_pagado NUMERIC(12,2) NOT NULL CHECK (monto_pagado > 0),
    moneda VARCHAR(3) DEFAULT 'PEN',
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pago_cpe FOREIGN KEY (id_comprobante, fecha_emision)
        REFERENCES comprobante_pago (id_comprobante, fecha_emision)
);

-- Tabla 13: Terminales y Cajas POS Conectadas por Sucursal
CREATE TABLE IF NOT EXISTS caja_pos_terminal (
    id_caja SERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    id_sucursal INT NOT NULL REFERENCES sucursal_fiscal(id_sucursal) ON DELETE RESTRICT,
    codigo_terminal VARCHAR(20) NOT NULL UNIQUE,
    ip_local VARCHAR(45),
    version_agente VARCHAR(20) DEFAULT 'v2.4.1',
    estado VARCHAR(15) DEFAULT 'ACTIVO'
);

-- Tabla 14: Cola de Envíos y Reintentos Asíncronos hacia OSE/SUNAT
CREATE TABLE IF NOT EXISTS envio_ose_cola (
    id_envio BIGSERIAL PRIMARY KEY,
    id_comprobante BIGINT NOT NULL,
    fecha_emision DATE NOT NULL,
    endpoint_ose VARCHAR(150) NOT NULL,
    intentos INT NOT NULL DEFAULT 1,
    codigo_http INT DEFAULT 200,
    estado_cola VARCHAR(20) DEFAULT 'ENVIADO',
    fecha_ultimo_intento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_envio_cpe FOREIGN KEY (id_comprobante, fecha_emision)
        REFERENCES comprobante_pago (id_comprobante, fecha_emision)
);

-- Tabla 15: Usuarios Operadores de Negocio Multi-tenant SaaS
CREATE TABLE IF NOT EXISTS usuario_sistema_tenant (
    id_usuario SERIAL PRIMARY KEY,
    id_tenant INT NOT NULL REFERENCES empresa_emisora(id_tenant) ON DELETE RESTRICT,
    username VARCHAR(50) NOT NULL UNIQUE,
    nombre_completo VARCHAR(120) NOT NULL,
    rol_aplicacion VARCHAR(30) NOT NULL CHECK (rol_aplicacion IN ('ADMIN_TENANT', 'CONTADOR', 'CAJERO_POS', 'AUDITOR')),
    email VARCHAR(100) NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla 16: Bitácora Inmutable de Auditoría DDL/DML en PostgreSQL
CREATE TABLE IF NOT EXISTS auditoria_eventos_pg (
    id_evento BIGSERIAL PRIMARY KEY,
    tabla_afectada VARCHAR(60) NOT NULL,
    operacion VARCHAR(15) NOT NULL,
    id_registro BIGINT,
    usuario_bd VARCHAR(60) DEFAULT CURRENT_USER,
    detalle JSONB,
    fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
