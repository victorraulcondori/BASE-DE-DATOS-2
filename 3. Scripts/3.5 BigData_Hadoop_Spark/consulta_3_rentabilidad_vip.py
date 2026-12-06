import sys
from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import col, sum as spark_sum, round as spark_round, count as spark_count, desc, row_number, when

def main():
    print("=====================================================================")
    print("PROYECTO FACTURAFÁCIL - CONSULTA MAESTRA 3: RENTABILIDAD Y CLIENTES VIP")
    print("=====================================================================")

    spark = SparkSession.builder \
        .appName("FacturaFacil_Consulta_3_Rentabilidad_VIP") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("\n[1/3] [PostgreSQL] Leyendo comprobantes y clientes...")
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

    agg_df = pg_cpe_df \
        .join(pg_clientes_df, pg_cpe_df.id_cliente == pg_clientes_df.id_cliente, "inner") \
        .groupBy(
            pg_clientes_df.numero_documento.alias("cliente_doc"),
            pg_clientes_df.razon_social_nombres.alias("cliente_nombre")
        ) \
        .agg(
            spark_count("id_comprobante").alias("total_comprobantes"),
            spark_round(spark_sum("total_venta"), 2).alias("gasto_total_acumulado"),
            spark_round(spark_sum("total_igv"), 2).alias("igv_aportado")
        )

    ventana_ranking = Window.orderBy(desc("gasto_total_acumulado"))
    ranking_df = agg_df.withColumn("ranking", row_number().over(ventana_ranking)) \
        .withColumn(
            "segmento",
            when(col("gasto_total_acumulado") >= 7000, "VIP PLATINO")
            .when(col("gasto_total_acumulado") >= 3000, "VIP ORO")
            .otherwise("ESTÁNDAR")
        ) \
        .select(
            "ranking", "cliente_doc", "cliente_nombre", "total_comprobantes",
            "gasto_total_acumulado", "igv_aportado", "segmento"
        ) \
        .orderBy("ranking")

    print("\n--- RANKING CLIENTES VIP POR VOLUMEN DE FACTURACIÓN (TABLA COMPLETA) ---")
    ranking_df.show(100, truncate=False)

    print("[2/3] [Hadoop HDFS] Escribiendo ranking en HDFS...")
    hdfs_out_path = "hdfs://namenode:9000/facturafacil/consulta_3_rentabilidad_vip"
    ranking_df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(hdfs_out_path)

    print(f"Ranking VIP guardado en: {hdfs_out_path}")
    spark.stop()

if __name__ == "__main__":
    main()
