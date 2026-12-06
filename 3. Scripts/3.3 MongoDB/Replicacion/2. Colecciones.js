// ============================================================================
// 2. CREACIÓN DE 13 COLECCIONES DOCUMENTALES CON JSON SCHEMA EN MONGODB 7.0
// ============================================================================

use facturafacil_db;

// 1. Facturas, Boletas y Constancias de Recepción CDR (JSON Schema estricto)
db.createCollection("comprobantes_xml_cdr", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_comprobante", "id_tenant", "tipo_comprobante", "serie", "correlativo", "fecha_emision", "emisor", "receptor", "totales", "estado_sunat"],
      properties: {
        id_comprobante: { bsonType: "string", pattern: "^[FB][CD0-9][0-9]{2}-[0-9]{8}$" },
        id_tenant: { bsonType: "int" },
        tipo_comprobante: { enum: ["01", "03", "07", "08"] },
        serie: { bsonType: "string" },
        correlativo: { bsonType: "int" },
        fecha_emision: { bsonType: "date" },
        emisor: {
          bsonType: "object",
          required: ["ruc", "razon_social"],
          properties: {
            ruc: { bsonType: "string", pattern: "^(10|15|17|20)[0-9]{9}$" },
            razon_social: { bsonType: "string" }
          }
        },
        receptor: {
          bsonType: "object",
          required: ["num_doc", "razon_social"],
          properties: {
            tipo_doc: { enum: ["1", "6", "4", "7", "0"] },
            num_doc: { bsonType: "string" },
            razon_social: { bsonType: "string" }
          }
        },
        totales: {
          bsonType: "object",
          required: ["total_venta", "total_igv"],
          properties: {
            total_gravado: { bsonType: ["double", "int"] },
            total_igv: { bsonType: ["double", "int"] },
            total_venta: { bsonType: ["double", "int"] }
          }
        },
        xml_ubl_base64: { bsonType: "string" },
        hash_cpe_sha256: { bsonType: "string" },
        estado_sunat: { enum: ["PENDIENTE_ENVIO", "ACEPTADO", "RECHAZADO", "OBSERVADO", "ANULADO"] },
        cdr: {
          bsonType: "object",
          properties: {
            codigo_respuesta: { bsonType: "string" },
            descripcion_sunat: { bsonType: "string" },
            fecha_respuesta: { bsonType: "date" }
          }
        }
      }
    }
  }
});

// 2. Catálogo de Productos y Servicios por Tenant
db.createCollection("catalogo_productos");

// 3. Bitácora de Llamadas SOAP y Logs de Auditoría SUNAT
db.createCollection("logs_auditoria_sunat");

// 4. Notas Electrónicas de Crédito/Débito (XML UBL 2.1 + JSON Schema)
db.createCollection("notas_electronicas_xml", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["id_nota", "id_tenant", "tipo_nota", "serie", "correlativo", "cpe_referencia", "codigo_motivo", "estado_sunat"],
      properties: {
        id_nota: { bsonType: "string" },
        id_tenant: { bsonType: "int" },
        tipo_nota: { enum: ["07", "08"] },
        serie: { bsonType: "string" },
        correlativo: { bsonType: "int" },
        cpe_referencia: { bsonType: "string" },
        codigo_motivo: { bsonType: "string" },
        estado_sunat: { enum: ["ACEPTADO", "RECHAZADO", "PENDIENTE_ENVIO"] }
      }
    }
  }
});

// 5. Resúmenes Diarios de Boletas de Venta (RC-YYYYMMDD)
db.createCollection("resumenes_diarios_boletas");

// 6. Comunicaciones de Baja ante SUNAT (RA-YYYYMMDD)
db.createCollection("comunicaciones_baja");

// 7. Guías de Remisión Electrónicas XML (DespatchAdvice UBL 2.1)
db.createCollection("guias_remision_xml");

// 8. Cola de Webhooks Push hacia ERPs Externos
db.createCollection("webhooks_notificacion");

// 9. Plantillas PDF Personalizadas de Representación Impresa por Empresa
db.createCollection("plantillas_pdf_tenant");

// 10. Metadatos y Vigencia de Certificados Digitales X.509 (Sin Llave Privada)
db.createCollection("certificados_digitales_meta");

// 11. Historial de Correos SMTP con PDF/XML/CDR Adjuntos
db.createCollection("notificaciones_email_cdr");

// 12. Propuestas SIRE SUNAT (RVIE / RCE en JSON)
db.createCollection("reportes_sire_sunat");

// 13. Parámetros de Integración OSE/SUNAT y Límites por Plan SaaS
db.createCollection("configuracion_tenant_saas");
