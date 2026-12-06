-- ============================================================================
-- PROYECTO FACTURAFÁCIL - BASE DE DATOS TRANSACCIONAL ACID POSTGRESQL 16
-- Integrantes:
-- 1. Lavado Misari, Andriv Enrique (Líder - U24285101)
-- 2. Capcha Huaman, Diogo Said (U24219405)
-- 3. Vila Huarco, Jeremi Dario (U24233812)
-- 4. Quispe Rodriguez, Jean Pierre (U24271984)
-- 5. Condori Ponce, Victor Raul (U24206253)
-- ============================================================================

-- Creación portable de la base de datos principal (compatible Linux Docker / Windows)
CREATE DATABASE facturafacil_postgres
    WITH
    OWNER = postgres
    TEMPLATE = template0
    ENCODING = 'UTF8'
    LC_COLLATE = 'C'
    LC_CTYPE = 'C'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

COMMENT ON DATABASE facturafacil_postgres
    IS 'Base de datos transaccional central de FacturaFácil SaaS para emisión electrónica SUNAT UBL 2.1';
