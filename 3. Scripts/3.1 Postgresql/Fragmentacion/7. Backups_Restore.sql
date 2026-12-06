-- ============================================================================
-- 7. RUTINA DE RESPALDO Y RESTAURACIÓN EN POSTGRESQL 16
-- ============================================================================

-- COMANDO 1: Backup Lógico Integral Comprimido (Formato Custom pg_dump)
-- Ejecutar en línea de comandos (cmd / bash):
-- pg_dump -U postgres -h localhost -p 5432 -F c -b -v -f "4. Backups/facturafacil_pg_20260304.dump" facturafacil_postgres
-- Backup SQL plano universal (compatible PostgreSQL 16+):
-- pg_dump -U postgres -h localhost -p 5432 --clean --if-exists -f "4. Backups/facturafacil_pg_20260304.sql" facturafacil_postgres

-- COMANDO 2: Restauración Integral sobre Base Nueva
-- dropdb -U postgres -h localhost facturafacil_restored --if-exists
-- createdb -U postgres -h localhost facturafacil_restored
-- En PostgreSQL 16+ (volcado SQL universal):
-- psql -U postgres -h localhost -p 5432 -d facturafacil_restored -f "4. Backups/facturafacil_pg_20260304.sql"
-- En PostgreSQL 18+ (archivo binario custom .dump):
-- pg_restore -U postgres -h localhost -p 5432 -d facturafacil_restored --no-owner -v "4. Backups/facturafacil_pg_20260304.dump"
