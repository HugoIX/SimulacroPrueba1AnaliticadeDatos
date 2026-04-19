"""
Ejercicio 5 — Análisis con Pandas y Power BI (Parte A)
Lectura desde PostgreSQL leyendo tablas usando psycopg2 + pd.read_sql
"""

import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

# Configuración y Conexión
load_dotenv()
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "retailco_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

def main():
    print("=" * 60)
    print("EJERCICIO 5 — Análisis con Pandas")
    print("=" * 60)

    try:
        conn = psycopg2.connect(
            host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASSWORD
        )
        
        # 1. Top 10 SKU por revenue total
        print("\n📈 1. Top 10 SKU por revenue total:")
        query_top_sku = """
            SELECT p.sku, SUM(f.amount) as revenue_total
            FROM fact_ventas f
            JOIN dim_producto p ON f.producto_id = p.producto_id
            GROUP BY p.sku
            ORDER BY revenue_total DESC
            LIMIT 10;
        """
        df_top_sku = pd.read_sql(query_top_sku, conn)
        print(df_top_sku.to_string(index=False))

        # 2. Ventas totales por mes
        print("\n📅 2. Ventas totales (Revenue) por mes:")
        query_ventas_mes = """
            SELECT t.mes, t.nombre_mes, SUM(f.amount) as revenue_total
            FROM fact_ventas f
            JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
            GROUP BY t.mes, t.nombre_mes
            ORDER BY t.mes;
        """
        df_ventas_mes = pd.read_sql(query_ventas_mes, conn)
        print(df_ventas_mes.to_string(index=False))

        # 3. Ticket promedio por categoría de producto
        print("\n🛍️ 3. Ticket promedio por categoría de producto:")
        query_ticket_cat = """
            SELECT p.category, SUM(f.amount) / NULLIF(SUM(f.qty), 0) as ticket_promedio_real
            FROM fact_ventas f
            JOIN dim_producto p ON f.producto_id = p.producto_id
            GROUP BY p.category
            ORDER BY ticket_promedio_real DESC;
        """
        df_ticket_cat = pd.read_sql(query_ticket_cat, conn)
        print(df_ticket_cat.to_string(index=False))

        # 4. Revenue por canal de venta
        print("\n🚚 4. Revenue por canal de venta (ship-service-level):")
        query_canal = """
            SELECT e.ship_service_level, SUM(f.amount) as revenue_total
            FROM fact_ventas f
            JOIN dim_envio e ON f.envio_id = e.envio_id
            GROUP BY e.ship_service_level
            ORDER BY revenue_total DESC;
        """
        df_canal = pd.read_sql(query_canal, conn)
        print(df_canal.to_string(index=False))

        conn.close()
    except Exception as e:
        print(f"❌ Error de conexión o query: {e}")

if __name__ == "__main__":
    main()
