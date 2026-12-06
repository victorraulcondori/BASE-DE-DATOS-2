-- ============================================================================
-- PROYECTO FACTURAFÁCIL - CONFIGURACIÓN DEL KEYSPACE APACHE CASSANDRA 4.1
-- ARCHIVO: 1. Keyspace.cql
-- ============================================================================

-- Perfil Cluster Multi-Nodo (Producción con Factor de Replicación 3):
-- CREATE KEYSPACE IF NOT EXISTS facturafacil_ks
-- WITH replication = {'class': 'NetworkTopologyStrategy', 'datacenter1': 3}
-- AND durable_writes = true;

-- Perfil Desarrollo / Docker Compose Local (1 nodo activo):
CREATE KEYSPACE IF NOT EXISTS facturafacil_ks
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}
AND durable_writes = true;

USE facturafacil_ks;
