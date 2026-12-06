-- ============================================================================
-- PROYECTO: FACTURAFÁCIL - CAPA RELACIONAL EN ORACLE DATABASE 23c
-- ARCHIVO: 2. Tablas.sql (14 Entidades Corporativas + 5 Particiones Q1-Q4/MAX)
-- ============================================================================

ALTER SESSION SET CURRENT_SCHEMA = facturafacil_owner;

-- 1. Tabla de Empresas Emisoras (Multi-tenant SaaS)
CREATE TABLE empresa_emisora (
    id_tenant NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ruc VARCHAR2(11) NOT NULL UNIQUE,
    razon_social VARCHAR2(150) NOT NULL,
    nombre_comercial VARCHAR2(150),
    direccion_fiscal VARCHAR2(250) NOT NULL,
    ubigeo VARCHAR2(6) NOT NULL,
    usuario_sol VARCHAR2(20) NOT NULL,
    clave_sol VARCHAR2(50) NOT NULL,
    estado_contribuyente VARCHAR2(20) DEFAULT 'ACTIVO' NOT NULL,
    CONSTRAINT chk_ruc_format CHECK (REGEXP_LIKE(ruc, '^(10|15|17|20)[0-9]{9}$'))
);

-- 2. Tabla de Clientes Receptores
CREATE TABLE cliente_receptor (
    id_cliente NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    tipo_documento VARCHAR2(2) NOT NULL,
    numero_documento VARCHAR2(15) NOT NULL,
    razon_social VARCHAR2(150) NOT NULL,
    direccion VARCHAR2(250),
    CONSTRAINT fk_cliente_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 3. Tabla Particionada por Rango de Fecha: Documentos Tributarios (CPEs)
CREATE TABLE documentos_tributarios (
    id_comprobante NUMBER GENERATED ALWAYS AS IDENTITY,
    id_tenant NUMBER NOT NULL,
    id_cliente NUMBER NOT NULL,
    tipo_cpe VARCHAR2(2) NOT NULL,
    serie VARCHAR2(4) NOT NULL,
    correlativo NUMBER NOT NULL,
    fecha_emision DATE NOT NULL,
    hora_emision VARCHAR2(8) DEFAULT '00:00:00' NOT NULL,
    moneda VARCHAR2(3) DEFAULT 'PEN' NOT NULL,
    monto_gravado NUMBER(12,2) DEFAULT 0.00 NOT NULL,
    monto_igv NUMBER(12,2) DEFAULT 0.00 NOT NULL,
    total_venta NUMBER(12,2) NOT NULL,
    estado_sunat VARCHAR2(20) DEFAULT 'EMITIDO' NOT NULL,
    CONSTRAINT pk_doc_tributario PRIMARY KEY (id_comprobante, fecha_emision),
    CONSTRAINT fk_doc_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant),
    CONSTRAINT fk_doc_cliente FOREIGN KEY (id_cliente) REFERENCES cliente_receptor(id_cliente),
    CONSTRAINT chk_tipo_cpe CHECK (tipo_cpe IN ('01', '03', '07', '08'))
)
PARTITION BY RANGE (fecha_emision) (
    PARTITION p_2026_q1 VALUES LESS THAN (TO_DATE('2026-04-01', 'YYYY-MM-DD')),
    PARTITION p_2026_q2 VALUES LESS THAN (TO_DATE('2026-07-01', 'YYYY-MM-DD')),
    PARTITION p_2026_q3 VALUES LESS THAN (TO_DATE('2026-10-01', 'YYYY-MM-DD')),
    PARTITION p_2026_q4 VALUES LESS THAN (TO_DATE('2027-01-01', 'YYYY-MM-DD')),
    PARTITION p_max VALUES LESS THAN (MAXVALUE)
);

-- 4. Catálogo Plan Contable General Empresarial (PCGE SUNAT)
CREATE TABLE plan_contable_pcge (
    cuenta_pcge VARCHAR2(10) PRIMARY KEY,
    descripcion VARCHAR2(150) NOT NULL,
    tipo_cuenta VARCHAR2(20) NOT NULL,
    nivel NUMBER(1) NOT NULL,
    estado VARCHAR2(15) DEFAULT 'ACTIVO' NOT NULL
);

-- 5. Tipo de Cambio Oficial Diario SBS / SUNAT
CREATE TABLE tipo_cambio_sunat (
    fecha_tc DATE PRIMARY KEY,
    moneda_origen VARCHAR2(3) DEFAULT 'USD' NOT NULL,
    moneda_destino VARCHAR2(3) DEFAULT 'PEN' NOT NULL,
    tc_compra NUMBER(8,4) NOT NULL,
    tc_venta NUMBER(8,4) NOT NULL,
    fuente VARCHAR2(30) DEFAULT 'SBS_SUNAT' NOT NULL
);

-- 6. Libro Electrónico de Registro de Ventas e Ingresos (PLE 14.1)
CREATE TABLE libro_registro_ventas (
    id_registro_ple NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    periodo_tributario VARCHAR2(6) NOT NULL,
    cantidad_cpes NUMBER DEFAULT 0 NOT NULL,
    base_imponible NUMBER(14,2) DEFAULT 0.00 NOT NULL,
    total_igv NUMBER(14,2) DEFAULT 0.00 NOT NULL,
    importe_total NUMBER(14,2) DEFAULT 0.00 NOT NULL,
    estado_ple VARCHAR2(20) DEFAULT 'GENERADO' NOT NULL,
    CONSTRAINT fk_ple_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 7. Asiento Contable Automático por Operación Tributaria
CREATE TABLE asiento_contable (
    id_asiento NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    id_comprobante NUMBER,
    fecha_contable DATE NOT NULL,
    glosa VARCHAR2(200) NOT NULL,
    total_debe NUMBER(12,2) NOT NULL,
    total_haber NUMBER(12,2) NOT NULL,
    estado VARCHAR2(20) DEFAULT 'MAYORIZADO' NOT NULL,
    CONSTRAINT fk_asiento_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 8. Detalle Contable de Partida Doble (Debe / Haber PCGE)
CREATE TABLE detalle_asiento_contable (
    id_detalle_asiento NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_asiento NUMBER NOT NULL,
    cuenta_pcge VARCHAR2(10) NOT NULL,
    debe NUMBER(12,2) DEFAULT 0.00 NOT NULL,
    haber NUMBER(12,2) DEFAULT 0.00 NOT NULL,
    moneda VARCHAR2(3) DEFAULT 'PEN' NOT NULL,
    CONSTRAINT fk_det_asiento FOREIGN KEY (id_asiento) REFERENCES asiento_contable(id_asiento),
    CONSTRAINT fk_det_pcge FOREIGN KEY (cuenta_pcge) REFERENCES plan_contable_pcge(cuenta_pcge)
);

-- 9. Comprobantes de Retención Electrónicos (Régimen 3%)
CREATE TABLE comprobante_retencion (
    id_retencion NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    serie_ret VARCHAR2(4) NOT NULL,
    correlativo_ret NUMBER NOT NULL,
    ruc_agente_retenedor VARCHAR2(11) NOT NULL,
    tasa_retencion NUMBER(5,2) DEFAULT 3.00 NOT NULL,
    monto_retenido NUMBER(12,2) NOT NULL,
    fecha_emision DATE NOT NULL,
    CONSTRAINT fk_ret_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 10. Comprobantes de Percepción Electrónicos (Venta Interna 2%)
CREATE TABLE comprobante_percepcion (
    id_percepcion NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    serie_per VARCHAR2(4) NOT NULL,
    correlativo_per NUMBER NOT NULL,
    ruc_cliente VARCHAR2(11) NOT NULL,
    tasa_percepcion NUMBER(5,2) DEFAULT 2.00 NOT NULL,
    monto_percibido NUMBER(12,2) NOT NULL,
    fecha_emision DATE NOT NULL,
    CONSTRAINT fk_per_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 11. Detracciones SPOT Banco de la Nación
CREATE TABLE detraccion_spot_bn (
    id_detraccion NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    codigo_bien_servicio VARCHAR2(3) NOT NULL,
    cuenta_bn VARCHAR2(20) NOT NULL,
    numero_constancia VARCHAR2(20) NOT NULL,
    porcentaje NUMBER(5,2) NOT NULL,
    monto_detraccion NUMBER(12,2) NOT NULL,
    fecha_deposito DATE NOT NULL,
    CONSTRAINT fk_detr_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 12. Conciliación Bancaria Corporativa (BCP / BBVA / Interbank)
CREATE TABLE conciliacion_bancaria (
    id_conciliacion NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    banco VARCHAR2(40) NOT NULL,
    numero_cuenta VARCHAR2(30) NOT NULL,
    numero_operacion VARCHAR2(30) NOT NULL,
    monto_abonado NUMBER(12,2) NOT NULL,
    estado_cruce VARCHAR2(20) DEFAULT 'CONCILIADO' NOT NULL,
    fecha_movimiento DATE NOT NULL,
    CONSTRAINT fk_conc_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 13. Control de Cierres Contables Mensuales e Intangibilidad
CREATE TABLE periodo_contable_cierre (
    id_cierre NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tenant NUMBER NOT NULL,
    periodo_fiscal VARCHAR2(6) NOT NULL,
    usuario_cierre VARCHAR2(50) NOT NULL,
    fecha_cierre DATE DEFAULT SYSDATE NOT NULL,
    estado_bloqueo VARCHAR2(15) DEFAULT 'CERRADO' NOT NULL,
    CONSTRAINT fk_cierre_tenant FOREIGN KEY (id_tenant) REFERENCES empresa_emisora(id_tenant)
);

-- 14. Bitácora Corporativa de Auditoría PL/SQL en Oracle
CREATE TABLE bitacora_auditoria_oracle (
    id_bitacora NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    modulo VARCHAR2(50) NOT NULL,
    accion VARCHAR2(40) NOT NULL,
    usuario_oracle VARCHAR2(50) DEFAULT USER NOT NULL,
    detalle VARCHAR2(300) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);
