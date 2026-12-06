# FacturaFácil SaaS — Proyecto Final Base de Datos II (UTP)

Plataforma de facturación electrónica SUNAT con **persistencia políglota distribuida** (56 entidades totales, 800 tuplas por motor) y **analítica Big Data** en Docker.

## Estructura del Repositorio
- `1. Informe_Base_Datos.pdf` / `.docx`: Informe técnico final completo (62 páginas: PostgreSQL 16, Oracle 23c, MongoDB 7.0, Apache Cassandra 4.1, Hadoop HDFS 3.2, Apache Spark 3.3, Conclusiones y Anexos A–E).
- `2. Anexos/`:
  - `2.1 Project_Charter.pdf` / `.docx`
  - `2.2 Diccionario_datos.xlsx` (5 hojas: `PostgreSQL_Core`, `Oracle`, `MongoDB_NoSQL`, `Cassandra_BigData`, `BigData_HDFS_Spark` — 56 entidades documentadas a nivel de atributo)
  - `2.3 Business_Model_Canvas_y_Cronograma.pdf` / `.docx`
- `3. Scripts/`:
  - `3.1 Postgresql/Fragmentacion/` (`1..7` + `DiagramaLogico.jpg`)
  - `3.2 Oracle/` (`1..8` incl. `8. DataGuard_Config.sql` + `DiagramaLogico.jpg`)
  - `3.3 MongoDB/`:
    - `Replicacion/` (`0..8` incl. `8. Consultas_NoSQL.js` + `DiagramaLogico.jpg`)
    - `Fragmentacion/` (`1. Sharding_Setup.js`)
  - `3.4 Cassandra/` (`1..7` + `DiagramaLogico.jpg`)
  - `3.5 BigData_Hadoop_Spark/` (`consulta_1..3.py`, `docker-compose.yml`, `hadoop.env`, `README_BIGDATA.md`, `jars/postgresql-42.7.2.jar`, `jars/ojdbc8-19.3.0.0.jar`)
  - `3.6 Generador_Datos/` (`generate_data.py` — semilla determinística sincronizada de 800 tuplas con validación RUC SUNAT Módulo 11)
- `4. Backups/` (volcados verificados y coherentes con el dataset de 800 tuplas):
  - `facturafacil_pg_20260304.dump` (`222.3 KB` — archivo binario `pg_dump -Fc` generado en PostgreSQL 18.1, restaurable con `pg_restore` v18+)
  - `facturafacil_pg_20260304.sql` (`413.4 KB` — volcado SQL plano UTF-8 multiplataforma, compatible y restaurable directamente en PostgreSQL 16+)
  - `facturafacil_oracle_20260304.sql` (`307.1 KB` — exportación lógica DML de Oracle 23c) y `facturafacil_oracle_expdp.par` (`0.2 KB` — parámetros Oracle Data Pump `expdp`)
  - `facturafacil_mongo_20260304.archive.gz` (`18.3 KB` — respaldo comprimido NDJSON GZIP de MongoDB 7.0 restaurable vía `mongoimport --gzip`)
  - `metricas_backup.csv` (`48.7 KB` — exportación CSV de las 800 métricas diarias de Apache Cassandra 4.1)
- `5. Capturas_BigData_y_Suite/`: Evidencias de Spark, HDFS NameNode y FacturaFácil Web Suite (`1280x760`).
- `6. Presentacion_Sustentacion/`: Diapositivas oficiales de sustentación final (`Presentacion_FacturaFacil.pptx` y `.pdf`, 13 láminas).

## Integrantes
- Lavado Misari, Andriv Enrique (Líder) — U24285101
- Capcha Huaman, Diogo Said — U24219405
- Vila Huarco, Jeremi Dario — U24233812
- Quispe Rodriguez, Jean Pierre — U24271984
- Condori Ponce, Victor Raul — U24206253
