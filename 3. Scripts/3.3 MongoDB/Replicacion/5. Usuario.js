// ============================================================================
// 5. ADMINISTRACIÓN DE USUARIOS Y ROLES EN MONGODB 7.0 (5 Usuarios RBAC)
// ============================================================================

use facturafacil_db;

// 1. Usuario Operador de Emisión CPE y Webhooks
// Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
db.createUser({
  user: "usr_operador_cpe",
  pwd: "OperadorCpe2026!",
  roles: [
    { role: "readWrite", db: "facturafacil_db" }
  ]
});

// 2. Usuario Auditor Tributario (Solo Lectura sobre las 13 colecciones)
// Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
db.createUser({
  user: "usr_contador_auditor",
  pwd: "AuditorPassword2026!",
  roles: [
    { role: "read", db: "facturafacil_db" }
  ]
});

// 3. Usuario Gestor de Catálogo y Plantillas PDF
// Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
db.createUser({
  user: "usr_catalogo_saas",
  pwd: "CatalogoSaas2026!",
  roles: [
    { role: "readWrite", db: "facturafacil_db" }
  ]
});

// 4. Usuario Servicio ETL / Ingesta Analítica PySpark
// Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
db.createUser({
  user: "usr_spark_etl",
  pwd: "SparkEtlPassword2026!",
  roles: [
    { role: "read", db: "facturafacil_db" }
  ]
});

// 5. Usuario Administrador de Respaldos, Réplicas y Seguridad
// Responsable: Condori Ponce, Victor Raul - Cód. U24206253
db.createUser({
  user: "usr_backup_admin",
  pwd: "BackupAdmin2026!",
  roles: [
    { role: "dbAdmin", db: "facturafacil_db" },
    { role: "readWrite", db: "facturafacil_db" }
  ]
});
