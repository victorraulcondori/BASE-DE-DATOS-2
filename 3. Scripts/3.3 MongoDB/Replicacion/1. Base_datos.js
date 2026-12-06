// ============================================================================
// PROYECTO FACTURAFÁCIL - CONFIGURACIÓN DE BASE DE DATOS MONGODB 7.0
// ARCHIVO: 1. Base_datos.js
// ============================================================================

const dbName = "facturafacil_db";
db = db.getSiblingDB(dbName);

print(">>> Inicializando base de datos documental MongoDB 7.0: " + db.getName());
