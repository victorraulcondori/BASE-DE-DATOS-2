-- ============================================================================
-- PROYECTO: FACTURAFÁCIL - ALTA DISPONIBILIDAD Y REPLICACIÓN ORACLE DATA GUARD
-- ARCHIVO: 8. DataGuard_Config.sql (Physical Standby + Fast-Start Failover)
-- ============================================================================

-- 1. Habilitar Force Logging y Archivelog en el Nodo Primario (FREEPDB1 / FFPRIM)
-- ALTER DATABASE FORCE LOGGING;
-- ALTER DATABASE ADD SUPPLEMENTAL LOG DATA;

-- 2. Configuración de Redo Transport Asíncrono hacia Nodo Standby (FFSTBY)
-- ALTER SYSTEM SET LOG_ARCHIVE_CONFIG='DG_CONFIG=(ffprim,ffstby)' SCOPE=BOTH;
-- ALTER SYSTEM SET LOG_ARCHIVE_DEST_2='SERVICE=ffstby ASYNC VALID_FOR=(ONLINE_LOGFILES,PRIMARY_ROLE) DB_UNIQUE_NAME=ffstby' SCOPE=BOTH;
-- ALTER SYSTEM SET LOG_ARCHIVE_DEST_STATE_2='ENABLE' SCOPE=BOTH;

-- 3. Duplicación RMAN en Caliente para Crear el Physical Standby
-- rman TARGET sys/facturafacil2026@ffprim AUXILIARY sys/facturafacil2026@ffstby
-- DUPLICATE TARGET DATABASE FOR STANDBY FROM ACTIVE DATABASE DORECOVER NOFILENAMECHECK;

-- 4. Activar Managed Recovery (MRP0) en Nodo Standby y Broker Fast-Start Failover
-- ALTER DATABASE RECOVER MANAGED STANDBY DATABASE USING CURRENT LOGFILE DISCONNECT FROM SESSION;
-- DGMGRL> ENABLE CONFIGURATION;
-- DGMGRL> ENABLE FAST_START FAILOVER;

-- 5. Consulta de Monitoreo de Lag de Replicación en Tiempo Real
SELECT name, value, unit, time_computed
FROM V$DATAGUARD_STATS
WHERE name IN ('transport lag', 'apply lag', 'apply finish time');
