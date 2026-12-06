# Módulo Big Data — Apache Spark 3.3 + Hadoop HDFS 3.2 (FacturaFácil)

## Integración de las 4 Bases de Datos
- **consulta_1_conciliacion_fiscal.py**: Triple Join distribuido en memoria RAM entre PostgreSQL 16 (JDBC), Oracle Database 23c (OJDBC8) y MongoDB 7.0, con escritura particionada CSV en `hdfs://namenode:9000/facturafacil/consulta_1_conciliacion`.
- **consulta_2_auditoria_cdr.py**: Auditoría de comprobantes, emisores y constancias CDR SUNAT con persistencia en `hdfs://namenode:9000/facturafacil/consulta_2_auditoria_cdr`.
- **consulta_3_rentabilidad_vip.py**: Ranking analítico de clientes VIP por facturación e IGV aportado en `hdfs://namenode:9000/facturafacil/consulta_3_rentabilidad_vip`.

## Ejecución en Docker
```bash
docker exec -it ff-spark-master /spark/bin/spark-submit \
  --master spark://ff-spark-master:7077 \
  --jars /opt/spark/jars/postgresql-42.7.2.jar,/opt/spark/jars/ojdbc8-19.3.0.0.jar \
  /spark-scripts/consulta_1_conciliacion_fiscal.py
```
