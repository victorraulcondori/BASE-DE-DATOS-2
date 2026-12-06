-- ============================================================================
-- PROYECTO: FACTURAFÁCIL - CAPA RELACIONAL EN ORACLE DATABASE 23c
-- ARCHIVO: 5. Usuario.sql (5 Roles y 5 Usuarios RBAC Atribuidos por Integrante)
-- ============================================================================

ALTER SESSION SET CONTAINER = FREEPDB1;

-- 1. Rol para Terminales de Venta / Cajas POS
-- Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
CREATE ROLE rol_pos_oracle;
GRANT CREATE SESSION TO rol_pos_oracle;
GRANT SELECT, INSERT ON facturafacil_owner.documentos_tributarios TO rol_pos_oracle;
GRANT SELECT ON facturafacil_owner.cliente_receptor TO rol_pos_oracle;
GRANT SELECT ON facturafacil_owner.tipo_cambio_sunat TO rol_pos_oracle;
GRANT EXECUTE ON facturafacil_owner.sp_emitir_cpe_oracle TO rol_pos_oracle;

-- 2. Rol para Auditores Fiscales y Contabilidad (Solo Lectura sobre Entidades)
-- Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
CREATE ROLE rol_auditor_oracle;
GRANT CREATE SESSION TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.empresa_emisora TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.cliente_receptor TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.documentos_tributarios TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.libro_registro_ventas TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.asiento_contable TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.detalle_asiento_contable TO rol_auditor_oracle;
GRANT SELECT ON facturafacil_owner.bitacora_auditoria_oracle TO rol_auditor_oracle;

-- 3. Rol Contable Corporativo (Asientos PCGE, PLE, Detracciones y Cierres)
-- Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
CREATE ROLE rol_contable_oracle;
GRANT CREATE SESSION TO rol_contable_oracle;
GRANT SELECT, INSERT, UPDATE ON facturafacil_owner.asiento_contable TO rol_contable_oracle;
GRANT SELECT, INSERT, UPDATE ON facturafacil_owner.detalle_asiento_contable TO rol_contable_oracle;
GRANT SELECT, INSERT, UPDATE ON facturafacil_owner.libro_registro_ventas TO rol_contable_oracle;
GRANT SELECT, INSERT ON facturafacil_owner.conciliacion_bancaria TO rol_contable_oracle;
GRANT SELECT, INSERT ON facturafacil_owner.detraccion_spot_bn TO rol_contable_oracle;

-- 4. Rol Operador de Bajas, Retenciones y Percepciones SUNAT
-- Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
CREATE ROLE rol_bajas_oracle;
GRANT CREATE SESSION TO rol_bajas_oracle;
GRANT SELECT, UPDATE ON facturafacil_owner.documentos_tributarios TO rol_bajas_oracle;
GRANT SELECT, INSERT ON facturafacil_owner.comprobante_retencion TO rol_bajas_oracle;
GRANT SELECT, INSERT ON facturafacil_owner.comprobante_percepcion TO rol_bajas_oracle;
GRANT EXECUTE ON facturafacil_owner.sp_anular_cpe_oracle TO rol_bajas_oracle;

-- 5. Rol Servicio Analítico ETL PySpark & Auditoría de Cierres
-- Responsable: Condori Ponce, Victor Raul - Cód. U24206253
CREATE ROLE rol_etl_oracle;
GRANT CREATE SESSION TO rol_etl_oracle;
GRANT SELECT ON facturafacil_owner.empresa_emisora TO rol_etl_oracle;
GRANT SELECT ON facturafacil_owner.cliente_receptor TO rol_etl_oracle;
GRANT SELECT ON facturafacil_owner.documentos_tributarios TO rol_etl_oracle;
GRANT SELECT ON facturafacil_owner.periodo_contable_cierre TO rol_etl_oracle;
GRANT EXECUTE ON facturafacil_owner.sp_auditoria_cpe_oracle TO rol_etl_oracle;

-- Usuarios de Aplicación (1 por cada integrante del equipo)
CREATE USER usr_caja_lima IDENTIFIED BY "CajaLima2026!"
    DEFAULT TABLESPACE ts_facturafacil;
GRANT rol_pos_oracle TO usr_caja_lima;

CREATE USER usr_auditor_sunat IDENTIFIED BY "AuditorSunat2026!"
    DEFAULT TABLESPACE ts_facturafacil;
GRANT rol_auditor_oracle TO usr_auditor_sunat;

CREATE USER usr_contador_corp IDENTIFIED BY "ContadorCorp2026!"
    DEFAULT TABLESPACE ts_facturafacil;
GRANT rol_contable_oracle TO usr_contador_corp;

CREATE USER usr_operador_bajas IDENTIFIED BY "BajasOracle2026!"
    DEFAULT TABLESPACE ts_facturafacil;
GRANT rol_bajas_oracle TO usr_operador_bajas;

CREATE USER usr_spark_etl IDENTIFIED BY "SparkOracle2026!"
    DEFAULT TABLESPACE ts_facturafacil;
GRANT rol_etl_oracle TO usr_spark_etl;
