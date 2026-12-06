-- ============================================================================
-- 5. ADMINISTRACIÓN DE ROLES Y CONTROL DE ACCESO EN APACHE CASSANDRA 4.1
-- Proyecto FacturaFácil - 5 Roles RBAC Atribuidos por Integrante
-- ============================================================================

-- Rol 1: Escritor de Telemetría desde dispositivos POS móviles
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE ROLE IF NOT EXISTS ff_telemetria_writer
    WITH PASSWORD = 'PosPassword2026!' AND LOGIN = true;
GRANT SELECT, MODIFY ON KEYSPACE facturafacil_ks TO ff_telemetria_writer;

-- Rol 2: Lector de Analítica de Solo Lectura para Reporting y Big Data
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE ROLE IF NOT EXISTS ff_analytics_reader
    WITH PASSWORD = 'AnalystPassword2026!' AND LOGIN = true;
GRANT SELECT ON TABLE facturafacil_ks.metricas_emision_diaria TO ff_analytics_reader;
GRANT SELECT ON TABLE facturafacil_ks.historial_cdr_status TO ff_analytics_reader;
GRANT SELECT ON TABLE facturafacil_ks.latencia_ose_por_hora TO ff_analytics_reader;
GRANT SELECT ON TABLE facturafacil_ks.kpi_ventas_tiempo_real TO ff_analytics_reader;

-- Rol 3: Operador de Reintentos y Alertas de Certificados X.509
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE ROLE IF NOT EXISTS ff_ose_retry_operator
    WITH PASSWORD = 'RetryOse2026!' AND LOGIN = true;
GRANT SELECT, MODIFY ON TABLE facturafacil_ks.cola_reintentos_envio TO ff_ose_retry_operator;
GRANT SELECT, MODIFY ON TABLE facturafacil_ks.alertas_certificado_vencimiento TO ff_ose_retry_operator;

-- Rol 4: Auditor de Seguridad RBAC y Trazabilidad CDC
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE ROLE IF NOT EXISTS ff_security_auditor
    WITH PASSWORD = 'SecAuditor2026!' AND LOGIN = true;
GRANT SELECT ON TABLE facturafacil_ks.auditoria_accesos_usuarios TO ff_security_auditor;
GRANT SELECT ON TABLE facturafacil_ks.eventos_sincronizacion_cdc TO ff_security_auditor;

-- Rol 5: Operador de Snapshots, Exportación CSV y Métricas de Almacenamiento
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE ROLE IF NOT EXISTS ff_backup_operator
    WITH PASSWORD = 'BackupCas2026!' AND LOGIN = true;
GRANT SELECT ON TABLE facturafacil_ks.metricas_emision_diaria TO ff_backup_operator;
GRANT SELECT, MODIFY ON TABLE facturafacil_ks.metricas_uso_almacenamiento TO ff_backup_operator;
GRANT DESCRIBE ON KEYSPACE facturafacil_ks TO ff_backup_operator;
