-- ============================================================================
-- 3. ÍNDICES DE RENDIMIENTO Y RESTRICCIONES DE UNICIDAD FISCAL EN POSTGRESQL 16
-- Proyecto FacturaFácil - Asignación Individual por Integrante de Equipo
-- ============================================================================

\c facturafacil_postgres;

-- ÍNDICE 1: Unicidad Tributaria Legal (Serie + Correlativo por Empresa)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE UNIQUE INDEX IF NOT EXISTS idx_cpe_unicidad_fiscal
    ON comprobante_pago (id_tenant, tipo_comprobante, serie, correlativo, fecha_emision);

-- ÍNDICE 2: Búsqueda Compuesta de Clientes por Documento de Identidad
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE INDEX IF NOT EXISTS idx_cliente_doc_busqueda
    ON cliente_receptor (id_tenant, numero_documento);

-- ÍNDICE 3: Reportes Mensuales y Auditoría de Estados Tributarios
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE INDEX IF NOT EXISTS idx_cpe_fecha_estado
    ON comprobante_pago (id_tenant, fecha_emision DESC, estado_sunat);

-- ÍNDICE 4: Clave Foránea de Cliente para JOINs de Reportes Contables
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE INDEX IF NOT EXISTS idx_cpe_cliente_fk
    ON comprobante_pago (id_cliente);

-- ÍNDICE 5: Verificación Criptográfica y Antifraude de Hash CPE
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE INDEX IF NOT EXISTS idx_cpe_hash_sha256
    ON comprobante_pago (hash_cpe);

-- ÍNDICES 6-10: Optimización sobre tablas operativas complementarias
CREATE INDEX IF NOT EXISTS idx_detalle_cpe_compuesto
    ON detalle_comprobante (id_comprobante, fecha_emision, codigo_sku);

CREATE INDEX IF NOT EXISTS idx_pago_cpe_metodo
    ON medio_pago_transaccion (id_comprobante, fecha_emision, metodo_pago);

CREATE INDEX IF NOT EXISTS idx_envio_ose_estado
    ON envio_ose_cola (estado_cola, fecha_ultimo_intento DESC);

CREATE INDEX IF NOT EXISTS idx_nota_ref_cpe
    ON nota_credito_debito (id_tenant, id_cpe_referencia, fecha_emision DESC);

CREATE INDEX IF NOT EXISTS idx_auditoria_pg_tabla_fecha
    ON auditoria_eventos_pg (tabla_afectada, fecha_evento DESC);
