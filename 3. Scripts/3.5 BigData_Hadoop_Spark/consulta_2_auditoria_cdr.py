import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lit

def main():
    print("=====================================================================")
    print("PROYECTO FACTURAFÁCIL - CONSULTA MAESTRA 2: AUDITORÍA DE CDR Y ERRORES SUNAT")
    print("=====================================================================")

    spark = SparkSession.builder \
        .appName("FacturaFacil_Consulta_2_Auditoria_CDR") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("\n[1/3] [PostgreSQL] Leyendo empresas emisoras...")
    pg_empresas_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://ff-postgres:5432/facturafacil_postgres") \
        .option("dbtable", "empresa_emisora") \
        .option("user", "postgres") \
        .option("password", "facturafacil2026") \
        .option("driver", "org.postgresql.Driver") \
        .load()

    print("[2/3] [PostgreSQL] Leyendo comprobantes y clientes...")
    pg_cpe_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://ff-postgres:5432/facturafacil_postgres") \
        .option("dbtable", "comprobante_pago") \
        .option("user", "postgres") \
        .option("password", "facturafacil2026") \
        .option("driver", "org.postgresql.Driver") \
        .load()

    pg_clientes_df = spark.read \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://ff-postgres:5432/facturafacil_postgres") \
        .option("dbtable", "cliente_receptor") \
        .option("user", "postgres") \
        .option("password", "facturafacil2026") \
        .option("driver", "org.postgresql.Driver") \
        .load()

    # Cruce para auditoría
    auditoria_df = pg_cpe_df \
        .join(pg_empresas_df, pg_cpe_df.id_tenant == pg_empresas_df.id_tenant, "inner") \
        .join(pg_clientes_df, pg_cpe_df.id_cliente == pg_clientes_df.id_cliente, "inner") \
        .select(
            pg_cpe_df.id_comprobante,
            pg_empresas_df.ruc.alias("ruc_emisor"),
            pg_empresas_df.razon_social.alias("emisor_nombre"),
            pg_clientes_df.numero_documento.alias("cliente_doc"),
            pg_clientes_df.razon_social_nombres.alias("cliente_nombre"),
            col("serie"),
            col("correlativo"),
            col("fecha_emision"),
            col("total_venta"),
            col("estado_sunat")
        ) \
        .orderBy("id_comprobante")

    print("\n--- REPORTE DE AUDITORÍA Y TRAZABILIDAD CDR (TABLA COMPLETA) ---")
    auditoria_df.show(1000, truncate=False)

    print("[3/3] [Hadoop HDFS] Escribiendo reporte de auditoría en HDFS...")
    hdfs_out_path = "hdfs://namenode:9000/facturafacil/consulta_2_auditoria_cdr"
    auditoria_df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(hdfs_out_path)

    print(f"Auditoría guardada exitosamente en: {hdfs_out_path}")
    spark.stop()

if __name__ == "__main__":
    main()
