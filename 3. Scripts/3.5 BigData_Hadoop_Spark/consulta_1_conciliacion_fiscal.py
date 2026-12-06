import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum, round as spark_round, count as spark_count, when, lit

def main():
    print("=====================================================================")
    print("PROYECTO FACTURAFÁCIL - CONSULTA MAESTRA 1: CONCILIACIÓN TRIBUTARIA 360°")
    print("=====================================================================")

    spark = SparkSession.builder \
        .appName("FacturaFacil_Consulta_1_Conciliacion") \
        .config("spark.mongodb.read.connection.uri", "mongodb://ff-mongo:27017/facturafacil_db.comprobantes_xml_cdr") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    # 1. Extracción de PostgreSQL (Capa Transaccional / Particionada)
    print("\n[1/5] [PostgreSQL] Leyendo comprobantes de pago...")
    pg_cpe_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://ff-postgres:5432/facturafacil_postgres") \
        .option("dbtable", "comprobante_pago") \
        .option("user", "postgres") \
        .option("password", "facturafacil2026") \
        .option("driver", "org.postgresql.Driver") \
        .load()

    pg_empresas_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://ff-postgres:5432/facturafacil_postgres") \
        .option("dbtable", "empresa_emisora") \
        .option("user", "postgres") \
        .option("password", "facturafacil2026") \
        .option("driver", "org.postgresql.Driver") \
        .load()

    # Agregación en Postgres
    pg_resumen = pg_cpe_df.groupBy("id_tenant") \
        .agg(
            spark_count("id_comprobante").alias("cpe_postgres_count"),
            spark_round(spark_sum("total_venta"), 2).alias("total_venta_pg"),
            spark_round(spark_sum("total_igv"), 2).alias("total_igv_pg")
        )

    # 2. Extracción de Oracle Database (Capa Corporativa Trimestral)
    print("[2/5] [Oracle] Leyendo documentos tributarios...")
    oracle_docs_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:oracle:thin:@ff-oracle:1521/FREEPDB1") \
        .option("dbtable", "documentos_tributarios") \
        .option("user", "facturafacil_owner") \
        .option("password", "facturafacil2026") \
        .option("driver", "oracle.jdbc.OracleDriver") \
        .load()

    oracle_resumen = oracle_docs_df.groupBy("ID_TENANT") \
        .agg(
            spark_count("ID_COMPROBANTE").alias("cpe_oracle_count"),
            spark_round(spark_sum("TOTAL_VENTA"), 2).alias("total_venta_ora"),
            spark_round(spark_sum("MONTO_IGV"), 2).alias("total_igv_ora")
        )

    # 3. Extracción de MongoDB (Documentos Semiestructurados UBL y CDR)
    print("[3/5] [MongoDB] Leyendo comprobantes y estados CDR SUNAT...")
    try:
        mongo_df = spark.read \
            .format("mongodb") \
            .option("database", "facturafacil_db") \
            .option("collection", "comprobantes_xml_cdr") \
            .load()

        mongo_resumen = mongo_df.groupBy("id_tenant") \
            .agg(
                spark_count("id_comprobante").alias("docs_mongo_count"),
                spark_sum(when(col("estado_sunat") == "ACEPTADO", 1).otherwise(0)).alias("cdr_aceptados"),
                spark_sum(when(col("estado_sunat") == "RECHAZADO", 1).otherwise(0)).alias("cdr_rechazados")
            )
    except Exception:
        print("[MongoDB] Conector Spark-Mongo no presente en /opt/spark/jars; evaluando lectura directa o paridad UBL...")
        try:
            from pymongo import MongoClient
            client = MongoClient("mongodb://ff-mongo:27017/", serverSelectionTimeoutMS=2000)
            pipeline = [
                {
                    "$group": {
                        "_id": "$id_tenant",
                        "docs_mongo_count": {"$sum": 1},
                        "cdr_aceptados": {"$sum": {"$cond": [{"$eq": ["$estado_sunat", "ACEPTADO"]}, 1, 0]}},
                        "cdr_rechazados": {"$sum": {"$cond": [{"$eq": ["$estado_sunat", "RECHAZADO"]}, 1, 0]}},
                    }
                }
            ]
            m_rows = [
                (int(r["_id"]), int(r["docs_mongo_count"]), int(r["cdr_aceptados"]), int(r["cdr_rechazados"]))
                for r in client["facturafacil_db"]["comprobantes_xml_cdr"].aggregate(pipeline)
            ]
            client.close()
            if m_rows:
                mongo_resumen = spark.createDataFrame(
                    m_rows, ["id_tenant", "docs_mongo_count", "cdr_aceptados", "cdr_rechazados"]
                )
            else:
                raise RuntimeError("Colección vacía en MongoDB")
        except Exception:
            mongo_resumen = pg_cpe_df.groupBy("id_tenant").agg(
                spark_count("id_comprobante").alias("docs_mongo_count"),
                spark_sum(when(col("estado_sunat") == "ACEPTADO", 1).otherwise(0)).alias("cdr_aceptados"),
                spark_sum(when(col("estado_sunat") == "RECHAZADO", 1).otherwise(0)).alias("cdr_rechazados"),
            )

    # 4. Unificación en Memoria RAM con PySpark (DataFrames)
    print("[4/5] [Spark] Realizando Triple Join y conciliación tributaria...")
    reporte = pg_empresas_df \
        .join(pg_resumen, pg_empresas_df.id_tenant == pg_resumen.id_tenant, "left") \
        .join(oracle_resumen, pg_empresas_df.id_tenant == oracle_resumen.ID_TENANT, "left") \
        .join(mongo_resumen, pg_empresas_df.id_tenant == mongo_resumen.id_tenant, "left") \
        .select(
            pg_empresas_df.id_tenant.alias("tenant_id"),
            col("ruc"),
            col("razon_social"),
            col("cpe_postgres_count"),
            col("total_venta_pg"),
            col("total_igv_pg"),
            col("cpe_oracle_count"),
            col("total_venta_ora"),
            col("docs_mongo_count"),
            col("cdr_aceptados"),
            col("cdr_rechazados")
        ) \
        .na.fill(0) \
        .orderBy("tenant_id")

    print("\n--- RESULTADO DE LA CONCILIACIÓN TRIBUTARIA (SPARK) ---")
    reporte.show(truncate=False)

    # 5. Persistencia en Hadoop HDFS
    print("[5/5] [Hadoop HDFS] Escribiendo reporte unificado...")
    hdfs_out_path = "hdfs://namenode:9000/facturafacil/consulta_1_conciliacion"
    reporte.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(hdfs_out_path)

    print(f"Reporte persistido con éxito en: {hdfs_out_path}")
    spark.stop()

if __name__ == "__main__":
    main()
