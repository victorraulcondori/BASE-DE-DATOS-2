-- ============================================================================
-- PROYECTO: FACTURAFÁCIL - CAPA RELACIONAL EN ORACLE DATABASE 23c
-- ARCHIVO: 3. Indices.sql (Índices de Rendimiento Corporativos y Locales)
-- Asignación Individual por Integrante de Equipo
-- ============================================================================

ALTER SESSION SET CURRENT_SCHEMA = facturafacil_owner;

-- ÍNDICE 1: Unicidad Fiscal Local (Serie + Correlativo por Empresa y Fecha)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE UNIQUE INDEX idx_ora_cpe_unicidad
    ON documentos_tributarios (id_tenant, tipo_cpe, serie, correlativo, fecha_emision) LOCAL;

-- ÍNDICE 2: B-Tree de Integridad Referencial y Cruce de Cliente
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE INDEX idx_ora_doc_cliente
    ON documentos_tributarios (id_cliente);

-- ÍNDICE 3: Índice Compuesto Local por Estado Tributario y Fecha
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE INDEX idx_ora_doc_estado
    ON documentos_tributarios (estado_sunat, fecha_emision) LOCAL;

-- ÍNDICE 4: B-Tree Compuesto para Búsqueda Directa de Clientes por RUC/DNI
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE INDEX idx_ora_cliente_ruc
    ON cliente_receptor (id_tenant, numero_documento);

-- ÍNDICE 5: Índice Local de Rango de Montos de Venta Fiscal
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE INDEX idx_ora_doc_monto
    ON documentos_tributarios (total_venta, fecha_emision) LOCAL;

-- ÍNDICES 6-10: Rendimiento sobre Contabilidad PCGE, PLE, Retenciones y Conciliación
CREATE INDEX idx_ora_asiento_tenant_fecha
    ON asiento_contable (id_tenant, fecha_contable DESC);

CREATE INDEX idx_ora_det_asiento_pcge
    ON detalle_asiento_contable (id_asiento, cuenta_pcge);

CREATE UNIQUE INDEX idx_ora_ple_tenant_periodo
    ON libro_registro_ventas (id_tenant, periodo_tributario);

CREATE INDEX idx_ora_conciliacion_op
    ON conciliacion_bancaria (id_tenant, banco, numero_operacion);

CREATE INDEX idx_ora_detraccion_constancia
    ON detraccion_spot_bn (numero_constancia, fecha_deposito);
