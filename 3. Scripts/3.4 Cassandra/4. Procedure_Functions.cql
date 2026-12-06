-- ============================================================================
-- 4. FUNCIONES DEFINIDAS POR EL USUARIO (5 Java UDFs) Y 5 CONSULTAS ANALÍTICAS
-- Proyecto FacturaFácil - Asignación Individual por Integrante (Cassandra 4.1)
-- ============================================================================

USE facturafacil_ks;

-- ----------------------------------------------------------------------------
-- FUNCIÓN UDF 1: Cálculo de Base Imponible sin IGV (Java UDF)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION facturafacil_ks.fn_calcular_base_sin_igv (total_venta decimal)
CALLED ON NULL INPUT
RETURNS decimal
LANGUAGE java AS '
    if (total_venta == null) return java.math.BigDecimal.ZERO;
    return total_venta.divide(new java.math.BigDecimal("1.18"), 2, java.math.RoundingMode.HALF_UP);
';

-- ----------------------------------------------------------------------------
-- FUNCIÓN UDF 2: Clasificación de Latencia OSE/SUNAT (Java UDF)
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION facturafacil_ks.fn_clasificar_latencia_ose (latencia_ms double)
CALLED ON NULL INPUT
RETURNS text
LANGUAGE java AS '
    if (latencia_ms == null || latencia_ms.doubleValue() <= 150.0) return "OPTIMA";
    if (latencia_ms.doubleValue() <= 350.0) return "MODERADA";
    return "DEGRADADA_SLA";
';

-- ----------------------------------------------------------------------------
-- FUNCIÓN UDF 3: Evaluación de Severidad de Código CDR SUNAT (Java UDF)
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION facturafacil_ks.fn_evaluar_riesgo_cdr (codigo_error int)
CALLED ON NULL INPUT
RETURNS text
LANGUAGE java AS '
    if (codigo_error == null || codigo_error.intValue() == 0) return "SIN_OBSERVACION";
    if (codigo_error.intValue() >= 2000 && codigo_error.intValue() < 3000) return "RECHAZO_CRITICO_SUNAT";
    return "EXCEPCION_TECNICA_OSE";
';

-- ----------------------------------------------------------------------------
-- FUNCIÓN UDF 4: Cálculo Determinista de IGV (18%) en Cassandra (Java UDF)
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION facturafacil_ks.fn_calcular_igv_cql (subtotal decimal)
CALLED ON NULL INPUT
RETURNS decimal
LANGUAGE java AS '
    if (subtotal == null) return java.math.BigDecimal.ZERO;
    return subtotal.multiply(new java.math.BigDecimal("0.18")).setScale(2, java.math.RoundingMode.HALF_UP);
';

CREATE OR REPLACE FUNCTION facturafacil_ks.fn_calcular_igv_cql (subtotal double)
CALLED ON NULL INPUT
RETURNS double
LANGUAGE java AS '
    if (subtotal == null) return Double.valueOf(0.0);
    return Double.valueOf(Math.round(subtotal * 0.18 * 100.0) / 100.0);
';

-- ----------------------------------------------------------------------------
-- FUNCIÓN UDF 5: Clasificación de Ticket Promedio Fiscal (Java UDF)
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION facturafacil_ks.fn_clasificar_ticket (monto decimal)
CALLED ON NULL INPUT
RETURNS text
LANGUAGE java AS '
    if (monto == null || monto.compareTo(new java.math.BigDecimal("100.0")) < 0) return "TICKET_MENOR";
    if (monto.compareTo(new java.math.BigDecimal("700.0")) <= 0) return "TICKET_MEDIO";
    return "TICKET_MAYOR_FISCAL";
';

CREATE OR REPLACE FUNCTION facturafacil_ks.fn_clasificar_ticket (monto double)
CALLED ON NULL INPUT
RETURNS text
LANGUAGE java AS '
    if (monto == null || monto < 100.0) return "TICKET_MENOR";
    if (monto <= 700.0) return "TICKET_MEDIO";
    return "TICKET_MAYOR_FISCAL";
';

-- ============================================================================
-- 5 CONSULTAS ANALÍTICAS CQL (1 por Integrante)
-- ============================================================================

-- CONSULTA 1: Resumen de Facturación por Clave de Partición (Murmur3)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
SELECT ruc_emisor, periodo_mes, fecha_emision, total_comprobantes,
       total_monto_pen, fn_calcular_base_sin_igv(total_monto_pen) AS base_estimada,
       promedio_ticket, pico_concurrencia_min
FROM metricas_emision_diaria
WHERE ruc_emisor = '20601234565' AND periodo_mes = '2026-03';

-- CONSULTA 2: Trazabilidad Cronológica de Estados CDR para Auditoría
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
SELECT ruc_emisor, tipo_comprobante, id_comprobante, timestamp_evento,
       estado_cdr, codigo_error_sunat, fn_evaluar_riesgo_cdr(codigo_error_sunat) AS severidad
FROM historial_cdr_status
WHERE ruc_emisor = '20601234565' AND tipo_comprobante = '01'
ORDER BY timestamp_evento DESC
LIMIT 5;

-- CONSULTA 3: Monitoreo de Telemetría y Batería en Terminales POS Móviles
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
SELECT id_dispositivo_pos, fecha_operacion, timestamp_ping, nivel_bateria,
       tipo_conexion, latencia_ping_ms, version_app_movil
FROM telemetria_pos_movil
WHERE id_dispositivo_pos = 'POS-SURCO-01' AND fecha_operacion = '2026-03-01';

-- CONSULTA 4: Percentiles P50/P95/P99 de Latencia OSE/SUNAT por Hora con UDF
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
SELECT endpoint_ose, fecha, hora_utc, p50_ms, p95_ms,
       fn_clasificar_latencia_ose(p95_ms) AS sla_p95, total_requests
FROM latencia_ose_por_hora
WHERE endpoint_ose = 'https://e-factura.sunat.gob.pe/billService' AND fecha = '2026-03-01';

-- CONSULTA 5: Seguimiento de Errores Tributarios SUNAT y UDFs de Ticket
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
SELECT codigo_error, periodo_mes, timestamp_evento, ruc_emisor, id_comprobante, mensaje_detalle
FROM errores_sunat_agregados
WHERE codigo_error = 2324 AND periodo_mes = '2026-03'
LIMIT 5;
