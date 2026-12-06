// ============================================================================
// 8. CONSULTAS ANALÍTICAS NOSQL EN MONGODB 7.0 (5 Consultas Atribuidas)
// ============================================================================

use facturafacil_db;

// CONSULTA 1: Top 5 Clientes Receptores por Volumen de Venta e IGV Acumulado
// Responsable: Lavado Misari, Andriv Enrique (Líder) - Cód. U24285101
db.comprobantes_xml_cdr.aggregate([
  { $match: { estado_sunat: "ACEPTADO" } },
  { $group: {
      _id: "$receptor.razon_social",
      ruc_receptor: { $first: "$receptor.num_doc" },
      total_facturado: { $sum: "$totales.total_venta" },
      total_igv: { $sum: "$totales.total_igv" },
      cantidad_comprobantes: { $sum: 1 }
  }},
  { $sort: { total_facturado: -1 } },
  { $limit: 5 },
  { $project: {
      _id: 0,
      Cliente: "$_id",
      RUC_Receptor: "$ruc_receptor",
      Total_Facturado_PEN: { $round: ["$total_facturado", 2] },
      IGV_Acumulado_PEN: { $round: ["$total_igv", 2] },
      Cantidad_Comprobantes: "$cantidad_comprobantes",
      Estado_SUNAT: "ACEPTADO"
  }}
]);

// CONSULTA 2: Detección y Alerta de Comprobantes Rechazados por OSE / SUNAT
// Responsable: Capcha Huaman, Diogo Said - Cód. U24219405
db.comprobantes_xml_cdr.aggregate([
  { $match: { estado_sunat: "RECHAZADO" } },
  { $project: {
      _id: 0,
      id_comprobante: 1,
      emisor_ruc: "$emisor.ruc",
      codigo_respuesta_sunat: "$cdr.codigo_respuesta",
      descripcion_observacion: "$cdr.descripcion_sunat",
      estado_sunat: 1,
      timestamp_respuesta: "$cdr.fecha_respuesta"
  }},
  { $sort: { timestamp_respuesta: -1 } },
  { $limit: 5 }
]);

// CONSULTA 3: Resumen Ejecutivo Mensual por Tipo de Comprobante
// Responsable: Vila Huarco, Jeremi Dario - Cód. U24233812
db.comprobantes_xml_cdr.aggregate([
  { $group: {
      _id: "$tipo_comprobante",
      conteo: { $sum: 1 },
      base_gravada: { $sum: "$totales.total_gravado" },
      igv: { $sum: "$totales.total_igv" },
      total: { $sum: "$totales.total_venta" }
  }},
  { $project: {
      _id: 0,
      Tipo_CPE: {
        $switch: {
          branches: [
            { case: { $eq: ["$_id", "01"] }, then: "01 (FACTURA ELECTRONICA)" },
            { case: { $eq: ["$_id", "03"] }, then: "03 (BOLETA DE VENTA ELECTRONICA)" },
            { case: { $eq: ["$_id", "07"] }, then: "07 (NOTA DE CREDITO ELECTRONICA)" },
            { case: { $eq: ["$_id", "08"] }, then: "08 (NOTA DE DEBITO ELECTRONICA)" }
          ],
          default: "OTROS"
        }
      },
      Comprobantes_Emitidos: "$conteo",
      Base_Gravada_PEN: { $round: ["$base_gravada", 2] },
      Total_IGV_PEN: { $round: ["$igv", 2] },
      Total_Facturado_PEN: { $round: ["$total", 2] }
  }},
  { $sort: { Total_Facturado_PEN: -1 } }
]);

// CONSULTA 4: Auditoría de Latencias y Errores HTTP hacia Endpoints OSE/SUNAT
// Responsable: Quispe Rodriguez, Jean Pierre - Cód. U24271984
db.logs_auditoria_sunat.aggregate([
  { $group: {
      _id: { emisor_ruc: "$emisor_ruc", http_status: "$http_status" },
      total_peticiones: { $sum: 1 },
      latencia_promedio_ms: { $avg: "$tiempo_respuesta_ms" },
      latencia_maxima_ms: { $max: "$tiempo_respuesta_ms" }
  }},
  { $project: {
      _id: 0,
      emisor_ruc: "$_id.emisor_ruc",
      http_status: "$_id.http_status",
      total_peticiones: 1,
      latencia_promedio_ms: { $round: ["$latencia_promedio_ms", 2] },
      latencia_maxima_ms: 1
  }},
  { $sort: { emisor_ruc: 1, http_status: 1 } }
]);

// CONSULTA 5: Consolidado de Notas Electrónicas por Tenant y Motivo SUNAT
// Responsable: Condori Ponce, Victor Raul - Cód. U24206253
db.notas_electronicas_xml.aggregate([
  { $group: {
      _id: { tenant: "$id_tenant", codigo_motivo: "$codigo_motivo", estado: "$estado_sunat" },
      total_notas: { $sum: 1 },
      ultimo_correlativo: { $max: "$correlativo" }
  }},
  { $project: {
      _id: 0,
      id_tenant: "$_id.tenant",
      codigo_motivo: "$_id.codigo_motivo",
      estado_sunat: "$_id.estado",
      total_notas: 1,
      ultimo_correlativo: 1
  }},
  { $sort: { id_tenant: 1 } }
]);
