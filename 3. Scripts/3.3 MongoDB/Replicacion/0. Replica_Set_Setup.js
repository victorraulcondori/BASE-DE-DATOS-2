// ============================================================================
// PROYECTO: FACTURAFÁCIL - CONFIGURACIÓN DE REPLICA SET ASÍNCRONO MONGODB 7.0
// ARCHIVO: 0. Replica_Set_Setup.js (_id: rs-facturafacil | Puertos 27017-27019)
// ============================================================================

// Inicialización del Replica Set de 3 miembros (Primary + Secondary + Arbiter)
// En Docker Compose se resuelven por DNS interno (y se exponen en host 27017, 27018, 27019)
rs.initiate({
  _id: "rs-facturafacil",
  members: [
    { _id: 0, host: "ff-mongo-primary:27017", priority: 2 },
    { _id: 1, host: "ff-mongo-sec1:27017", priority: 1 },
    { _id: 2, host: "ff-mongo-arbiter:27017", arbiterOnly: true }
  ]
});

// Verificación de salud y latencia de replicación en oplog.rs:
// rs.status();
// rs.printSecondaryReplicationInfo();
