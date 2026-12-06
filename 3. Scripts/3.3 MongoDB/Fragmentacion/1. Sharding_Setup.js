// ============================================================================
// PROYECTO FACTURAFÁCIL - FRAGMENTACIÓN HORIZONTAL (SHARDING) MONGODB 7.0
// ARCHIVO: 3.3 MongoDB/Fragmentacion/1. Sharding_Setup.js
// PROPÓSITO: Distribución horizontal multi-tenant sobre mongos usando hashed shard key
// ============================================================================

// Conectarse al router mongos del clúster sharded:
// mongosh mongodb://ff-mongos:27017

// 1. Habilitar Sharding a nivel de base de datos facturafacil_db
sh.enableSharding("facturafacil_db");

// 2. Garantizar índices shard key antes de segmentar colecciones con datos
const fdb = db.getSiblingDB("facturafacil_db");
fdb.comprobantes_xml_cdr.createIndex({ id_tenant: "hashed" });
fdb.notas_electronicas_xml.createIndex({ id_tenant: "hashed" });
fdb.logs_auditoria_sunat.createIndex({ emisor_ruc: 1, timestamp: 1 });
fdb.guias_remision_xml.createIndex({ id_tenant: "hashed" });

// 3. Fragmentar horizontalmente colecciones críticas por Shard Key Hashed / Compuesto
sh.shardCollection("facturafacil_db.comprobantes_xml_cdr", { id_tenant: "hashed" });
sh.shardCollection("facturafacil_db.notas_electronicas_xml", { id_tenant: "hashed" });
sh.shardCollection("facturafacil_db.logs_auditoria_sunat", { emisor_ruc: 1, timestamp: 1 });
sh.shardCollection("facturafacil_db.guias_remision_xml", { id_tenant: "hashed" });

// 4. Inspección de chunks y distribución entre shards
// sh.status();
print(">>> Configuración de Sharding horizontal aplicada sobre 4 colecciones de alto volumen.");
