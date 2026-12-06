/**
 * ============================================================================
 * PROYECTO: FACTURAFÁCIL - SaaS e-Invoicing & Accounting Multi-tenant
 * ARCHIVO: 7. Backups_Restore.js
 * MOTOR: MongoDB 7.0 (Replica Set rs-facturafacil | Puertos 27017-27019)
 * PROPÓSITO: Procedimientos y comandos oficiales de respaldo y restauración
 *            para colecciones BSON y metadatos de índices.
 * ============================================================================
 */

// 1. Comando Oficial de Exportación Comprimida NDJSON GZIP (800 comprobantes XML/CDR)
// mongoexport --host localhost:27017 --db facturafacil_db --collection comprobantes_xml_cdr \
//             --out - | gzip > "../../4. Backups/facturafacil_mongo_20260304.archive.gz"
//
// Alternativa BSON completa (mongodump con compresión gzip):
// mongodump --host localhost:27017 --db facturafacil_db \
//           --archive="../../4. Backups/facturafacil_mongo_full_bson.archive.gz" --gzip
//
print(">>> [INFO] Para generar el respaldo comprimido NDJSON GZIP de MongoDB ejecute:");
print("    mongoexport --host localhost:27017 --db facturafacil_db --collection comprobantes_xml_cdr | gzip > \"../../4. Backups/facturafacil_mongo_20260304.archive.gz\"");

// 2. Comando Oficial de Restauración desde NDJSON GZIP (mongoimport)
// mongoimport --host localhost:27017 --db facturafacil_db --collection comprobantes_xml_cdr \
//             --drop --gzip --file "../../4. Backups/facturafacil_mongo_20260304.archive.gz"
//
// Para archivos BSON generados con mongodump --archive:
// mongorestore --host localhost:27017 --archive="../../4. Backups/facturafacil_mongo_full_bson.archive.gz" --gzip --drop
//
print(">>> [INFO] Para restaurar los comprobantes desde facturafacil_mongo_20260304.archive.gz ejecute:");
print("    mongoimport --host localhost:27017 --db facturafacil_db --collection comprobantes_xml_cdr --drop --gzip --file \"../../4. Backups/facturafacil_mongo_20260304.archive.gz\"");

// 3. Verificación de Estado del Replica Set tras Restauración
try {
    const status = rs.status();
    print(">>> Estado del Replica Set tras verificación: " + status.set);
    print(">>> Nodo Primario: " + status.members.find(m => m.stateStr === "PRIMARY").name);
} catch (e) {
    print(">>> [AVISO] Ejecutar rs.status() dentro de mongosh conectado al clúster para verificar salud.");
}
