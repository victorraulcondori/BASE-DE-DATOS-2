// ============================================================================
// 3. CREACIÓN Y VALIDACIÓN DE ÍNDICES COMPUESTOS Y TTL EN MONGODB 7.0
// Proyecto FacturaFácil - Asignación Individual por Integrante
// ============================================================================

use facturafacil_db;

// ÍNDICE 1: Búsqueda Cronológica por Emisor y Fecha de Emisión
// Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
db.comprobantes_xml_cdr.createIndex({ "emisor.ruc": 1, "fecha_emision": -1 }, { name: "idx_emisor_fecha_desc" });

// ÍNDICE 2: Unicidad de Comprobante por Tenant
// Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
db.comprobantes_xml_cdr.createIndex({ "id_tenant": 1, "id_comprobante": 1 }, { unique: true, name: "idx_tenant_id_cpe_unique" });

// ÍNDICE 3: Detección Rápida de Rechazos y Estados CDR SUNAT
// Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
db.comprobantes_xml_cdr.createIndex({ "estado_sunat": 1, "cdr.codigo_respuesta": 1 }, { name: "idx_estado_rechazos_sunat" });

// ÍNDICE 4: Expiración Automática TTL (90 días) sobre Logs SOAP OSE/SUNAT
// Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
db.logs_auditoria_sunat.createIndex({ "timestamp": 1 }, { expireAfterSeconds: 7776000, name: "idx_logs_ttl_90d" });

// ÍNDICE 5: Búsqueda Única de SKU por Tenant en Catálogo de Productos
// Responsable: Condori Ponce, Victor Raul - Cód. U24206253
db.catalogo_productos.createIndex({ "id_tenant": 1, "codigo_sku": 1 }, { unique: true, name: "idx_cat_sku_tenant" });

// ÍNDICES 6-10: Sharding y Colecciones Operacionales Complementarias
db.comprobantes_xml_cdr.createIndex({ "id_tenant": "hashed" }, { name: "idx_shard_tenant_hashed" });
db.notas_electronicas_xml.createIndex({ "id_tenant": 1, "cpe_referencia": 1 }, { name: "idx_nota_cpe_ref" });
db.resumenes_diarios_boletas.createIndex({ "id_tenant": 1, "fecha_resumen": -1 }, { name: "idx_rc_tenant_fecha" });
db.comunicaciones_baja.createIndex({ "id_tenant": 1, "identificador_ra": 1 }, { unique: true, name: "idx_ra_unique" });
db.webhooks_notificacion.createIndex({ "estado_entrega": 1, "fecha_evento": -1 }, { name: "idx_webhook_estado" });
