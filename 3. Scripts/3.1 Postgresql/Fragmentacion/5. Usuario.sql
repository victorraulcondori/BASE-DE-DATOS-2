-- ============================================================================
-- 5. SEGURIDAD Y CONTROL DE ACCESO BASADO EN ROLES (RBAC) EN POSTGRESQL 16
-- Proyecto FacturaFácil - 5 Roles/Usuarios Atribuidos por Integrante
-- ============================================================================

\c facturafacil_postgres;

-- 1. Rol POS Facturador (Emisión en cajas registradoras y terminales móviles)
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE ROLE rol_pos_emisor WITH LOGIN PASSWORD 'PosSeguro2026!';
GRANT CONNECT ON DATABASE facturafacil_postgres TO rol_pos_emisor;
GRANT USAGE ON SCHEMA public TO rol_pos_emisor;
GRANT SELECT, INSERT ON TABLE comprobante_pago, detalle_comprobante, medio_pago_transaccion, envio_ose_cola TO rol_pos_emisor;
GRANT SELECT, UPDATE ON TABLE serie_correlativo TO rol_pos_emisor;
GRANT SELECT ON TABLE empresa_emisora, cliente_receptor, sucursal_fiscal, caja_pos_terminal, catalogo_tributos_sunat, unidad_medida_sunat TO rol_pos_emisor;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO rol_pos_emisor;

-- 2. Rol Auditor Tributario SUNAT (Solo lectura sobre las 16 entidades)
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE ROLE rol_auditor_fiscal WITH LOGIN PASSWORD 'AuditorSeguro2026!';
GRANT CONNECT ON DATABASE facturafacil_postgres TO rol_auditor_fiscal;
GRANT USAGE ON SCHEMA public TO rol_auditor_fiscal;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO rol_auditor_fiscal;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA public FROM rol_auditor_fiscal;

-- 3. Rol Contador Tributario (Gestión de notas, guías y bitácora)
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE ROLE rol_contador_erp WITH LOGIN PASSWORD 'ContadorSeguro2026!';
GRANT CONNECT ON DATABASE facturafacil_postgres TO rol_contador_erp;
GRANT USAGE ON SCHEMA public TO rol_contador_erp;
GRANT SELECT, INSERT, UPDATE ON TABLE nota_credito_debito, guia_remision_remitente, detalle_guia_remision TO rol_contador_erp;
GRANT SELECT ON TABLE comprobante_pago, detalle_comprobante, auditoria_eventos_pg TO rol_contador_erp;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO rol_contador_erp;

-- 4. Rol Operador de Bajas y Contingencia OSE/SUNAT
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE ROLE rol_operador_ose WITH LOGIN PASSWORD 'OseOperador2026!';
GRANT CONNECT ON DATABASE facturafacil_postgres TO rol_operador_ose;
GRANT USAGE ON SCHEMA public TO rol_operador_ose;
GRANT SELECT, UPDATE ON TABLE comprobante_pago, envio_ose_cola TO rol_operador_ose;
GRANT SELECT, INSERT ON TABLE auditoria_eventos_pg TO rol_operador_ose;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO rol_operador_ose;

-- 5. Rol Servicio Analítico ETL PySpark (Lectura de tablas de análisis Big Data)
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE ROLE rol_etl_bigdata WITH LOGIN PASSWORD 'EtlBigData2026!';
GRANT CONNECT ON DATABASE facturafacil_postgres TO rol_etl_bigdata;
GRANT USAGE ON SCHEMA public TO rol_etl_bigdata;
GRANT SELECT ON TABLE empresa_emisora, cliente_receptor, comprobante_pago, detalle_comprobante, nota_credito_debito, medio_pago_transaccion TO rol_etl_bigdata;
