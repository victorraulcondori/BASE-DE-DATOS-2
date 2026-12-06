-- ============================================================================
-- 2. TABLAS DE SERIES TEMPORALES Y TELEMETRÍA EN APACHE CASSANDRA 4.1
-- Total de entidades distribuidas Cassandra: 13 column families
-- ============================================================================

USE facturafacil_ks;

-- 1. Métricas de Emisión Diaria por Emisor
CREATE TABLE IF NOT EXISTS metricas_emision_diaria (
    ruc_emisor text,
    periodo_mes text,
    fecha_emision date,
    total_comprobantes int,
    total_monto_pen decimal,
    total_igv_pen decimal,
    promedio_ticket decimal,
    pico_concurrencia_min int,
    PRIMARY KEY ((ruc_emisor, periodo_mes), fecha_emision)
) WITH CLUSTERING ORDER BY (fecha_emision DESC);

-- 2. Trazabilidad Cronológica de Constancias CDR
CREATE TABLE IF NOT EXISTS historial_cdr_status (
    ruc_emisor text,
    tipo_comprobante text,
    timestamp_evento timestamp,
    id_comprobante text,
    estado_cdr text,
    codigo_error_sunat int,
    tiempo_respuesta_ms int,
    PRIMARY KEY ((ruc_emisor, tipo_comprobante), timestamp_evento, id_comprobante)
) WITH CLUSTERING ORDER BY (timestamp_evento DESC, id_comprobante ASC);

-- 3. Telemetría de Dispositivos POS Móviles en Ruta
CREATE TABLE IF NOT EXISTS telemetria_pos_movil (
    id_dispositivo_pos text,
    fecha_operacion date,
    timestamp_ping timestamp,
    id_cajero int,
    ruc_emisor text,
    nivel_bateria int,
    tipo_conexion text,
    latencia_ping_ms double,
    version_app_movil text,
    PRIMARY KEY ((id_dispositivo_pos, fecha_operacion), timestamp_ping)
) WITH CLUSTERING ORDER BY (timestamp_ping DESC);

-- 4. Latencia P50/P95/P99 por Endpoint OSE/SUNAT por Hora
CREATE TABLE IF NOT EXISTS latencia_ose_por_hora (
    endpoint_ose text,
    fecha date,
    hora_utc int,
    p50_ms double,
    p95_ms double,
    p99_ms double,
    total_requests int,
    PRIMARY KEY ((endpoint_ose, fecha), hora_utc)
) WITH CLUSTERING ORDER BY (hora_utc DESC);

-- 5. Contadores y Trazas Agregadas de Errores SUNAT
CREATE TABLE IF NOT EXISTS errores_sunat_agregados (
    codigo_error int,
    periodo_mes text,
    timestamp_evento timestamp,
    ruc_emisor text,
    id_comprobante text,
    mensaje_detalle text,
    PRIMARY KEY ((codigo_error, periodo_mes), timestamp_evento)
) WITH CLUSTERING ORDER BY (timestamp_evento DESC);

-- 6. Sesiones Activas de Cajas POS con Expiración Automática (TTL 24h)
CREATE TABLE IF NOT EXISTS sesiones_pos_activas (
    id_tenant int,
    id_dispositivo_pos text,
    usuario_cajero text,
    ip_origen text,
    ultimo_heartbeat timestamp,
    PRIMARY KEY (id_tenant, id_dispositivo_pos)
) WITH default_time_to_live = 86400;

-- 7. Cola Distribuida de Reintentos de Envío OSE/SUNAT
CREATE TABLE IF NOT EXISTS cola_reintentos_envio (
    estado_cola text,
    bucket_hora text,
    id_comprobante text,
    ruc_emisor text,
    intentos int,
    ultimo_error text,
    proximo_reintento timestamp,
    PRIMARY KEY ((estado_cola, bucket_hora), id_comprobante)
);

-- 8. Consumo Rate-Limit API REST por Tenant y Minuto
CREATE TABLE IF NOT EXISTS consumo_api_por_tenant (
    id_tenant int,
    periodo_mes text,
    minuto_ventana timestamp,
    requests_totales int,
    requests_2xx int,
    requests_4xx_5xx int,
    PRIMARY KEY ((id_tenant, periodo_mes), minuto_ventana)
) WITH CLUSTERING ORDER BY (minuto_ventana DESC);

-- 9. Eventos CDC de Replicación Asíncrona entre Motores
CREATE TABLE IF NOT EXISTS eventos_sincronizacion_cdc (
    motor_origen text,
    fecha date,
    id_evento timeuuid,
    tabla_origen text,
    motor_destino text,
    estado_sync text,
    latencia_ms int,
    PRIMARY KEY ((motor_origen, fecha), id_evento)
) WITH CLUSTERING ORDER BY (id_evento DESC);

-- 10. Alertas Temporales de Vencimiento de Certificados X.509
CREATE TABLE IF NOT EXISTS alertas_certificado_vencimiento (
    estado_alerta text,
    fecha_evaluacion date,
    ruc_emisor text,
    dias_restantes int,
    huella_sha256 text,
    PRIMARY KEY ((estado_alerta, fecha_evaluacion), ruc_emisor)
);

-- 11. Métricas Mensuales de Almacenamiento XML/PDF/HDFS por Tenant
CREATE TABLE IF NOT EXISTS metricas_uso_almacenamiento (
    id_tenant int,
    anio int,
    mes int,
    xml_mb double,
    cdr_mb double,
    pdf_mb double,
    total_archivos int,
    PRIMARY KEY ((id_tenant, anio), mes)
) WITH CLUSTERING ORDER BY (mes DESC);

-- 12. Auditoría Cronológica de Accesos RBAC de Usuarios
CREATE TABLE IF NOT EXISTS auditoria_accesos_usuarios (
    username text,
    fecha date,
    timestamp_acceso timestamp,
    rol_aplicado text,
    accion text,
    ip_cliente text,
    resultado text,
    PRIMARY KEY ((username, fecha), timestamp_acceso)
) WITH CLUSTERING ORDER BY (timestamp_acceso DESC);

-- 13. KPI de Ventas en Tiempo Real por Ventanas de 5 Minutos
CREATE TABLE IF NOT EXISTS kpi_ventas_tiempo_real (
    ruc_emisor text,
    id_sucursal int,
    fecha date,
    ventana_5min text,
    monto_pen decimal,
    cantidad_cpe int,
    PRIMARY KEY ((ruc_emisor, id_sucursal, fecha), ventana_5min)
) WITH CLUSTERING ORDER BY (ventana_5min DESC);
