-- ============================================================================
-- PROYECTO: FACTURAFÁCIL - CAPA RELACIONAL EN ORACLE DATABASE 23c
-- ARCHIVO: 7. Backups_Restore.sql
-- ============================================================================

-- COMANDO 1: Configuración de Directorio Data Pump en Oracle 23c (FREEPDB1)
-- ALTER SESSION SET CONTAINER = FREEPDB1;
-- CREATE OR REPLACE DIRECTORY DATA_PUMP_DIR AS '/opt/oracle/admin/FREE/dpdump';
-- GRANT READ, WRITE ON DIRECTORY DATA_PUMP_DIR TO facturafacil_owner;

-- COMANDO 2: Exportación Data Pump con archivo de parámetros real
-- expdp parfile=4. Backups/facturafacil_oracle_expdp.par

-- COMANDO 3: Respaldo Lógico SQL Completo y Ejecutable (14 Tablas + 800 Documentos)
-- sqlplus facturafacil_owner/facturafacil2026@FREEPDB1 @4. Backups/facturafacil_oracle_20260304.sql

-- COMANDO 4: Restauración Data Pump (impdp)
-- impdp facturafacil_owner/facturafacil2026@FREEPDB1 \
--       SCHEMAS=facturafacil_owner \
--       DIRECTORY=DATA_PUMP_DIR \
--       DUMPFILE=facturafacil_oracle_live_%U.dmp \
--       TABLE_EXISTS_ACTION=REPLACE
