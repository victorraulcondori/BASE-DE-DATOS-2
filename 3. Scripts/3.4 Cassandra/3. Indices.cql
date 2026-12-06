-- ============================================================================
-- 3. ÍNDICES SECUNDARIOS EN APACHE CASSANDRA 4.1 (5 Índices Atribuidos)
-- ============================================================================

USE facturafacil_ks;

-- ÍNDICE 1: Filtrado rápido de comprobantes por estado CDR (ACEPTADO / RECHAZADO)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE INDEX IF NOT EXISTS idx_historial_estado_cdr
    ON historial_cdr_status (estado_cdr);

-- ÍNDICE 2: Búsqueda de telemetría de dispositivos POS por RUC emisor
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE INDEX IF NOT EXISTS idx_telemetria_ruc_emisor
    ON telemetria_pos_movil (ruc_emisor);

-- ÍNDICE 3: Monitoreo de estado de sincronización CDC entre motores
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE INDEX IF NOT EXISTS idx_cdc_estado_sync
    ON eventos_sincronizacion_cdc (estado_sync);

-- ÍNDICE 4: Auditoría de accesos RBAC por resultado (OK / DENEGADO)
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE INDEX IF NOT EXISTS idx_accesos_resultado
    ON auditoria_accesos_usuarios (resultado);

-- ÍNDICE 5: Filtrado de errores agregados SUNAT por RUC emisor
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE INDEX IF NOT EXISTS idx_errores_sunat_ruc
    ON errores_sunat_agregados (ruc_emisor);
