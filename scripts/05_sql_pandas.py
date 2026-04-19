"""
Ejercicio 7 — SQL analítico ejecutado desde Pandas
Ejecuta las CTEs, Vistas y Window functions creadas en queries.sql
"""

import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "retailco_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

def main():
    print("=" * 60)
    print("EJERCICIO 7 — SQL analítico avanzado a través de Pandas")
    print("=" * 60)

    try:
        conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)
        
        # 1. Consulta simple
        print("\n📊 1. Total de ventas y cantidad de órdenes por mes:")
        q1 = """
        SELECT t.anio, t.mes, SUM(f.amount) AS total_ventas, COUNT(DISTINCT f.order_id) AS cant_ordenes
        FROM fact_ventas f JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
        GROUP BY t.anio, t.mes ORDER BY t.anio, t.mes;
        """
        print(pd.read_sql(q1, conn).to_string(index=False))

        # 2. CTE
        print("\n🚀 2. CTE: SKU superando su promedio histórico (Top N):")
        q2 = """
        WITH m AS ( SELECT f.producto_id, p.sku, t.anio, t.mes, SUM(f.amount) as venta_mes FROM fact_ventas f JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id JOIN dim_producto p ON f.producto_id=p.producto_id GROUP BY f.producto_id, p.sku, t.anio, t.mes ),
             p AS ( SELECT producto_id, sku, AVG(venta_mes) as prom FROM m GROUP BY producto_id, sku ),
             u AS ( SELECT producto_id, sku, venta_mes  FROM m WHERE anio = (SELECT MAX(anio) FROM m) AND mes = (SELECT MAX(mes) FROM m WHERE anio = (SELECT MAX(anio) FROM m)) )
        SELECT u.sku, u.venta_mes AS venta_ultimo_mes, p.prom FROM u JOIN p ON u.producto_id = p.producto_id WHERE u.venta_mes > p.prom ORDER BY u.venta_mes DESC LIMIT 5;
        """
        print(pd.read_sql(q2, conn).to_string(index=False))

        # 3. Vista
        print("\n👀 3. Crear vista 'ventas_por_categoria' y consultarla:")
        cur = conn.cursor()
        cur.execute("""
            CREATE OR REPLACE VIEW ventas_por_categoria AS
            SELECT p.category, SUM(f.amount) AS total_amount, SUM(f.qty) AS total_qty,
            CASE WHEN SUM(f.qty) = 0 THEN 0 ELSE SUM(f.amount)/SUM(f.qty) END as ticket_promedio
            FROM fact_ventas f JOIN dim_producto p ON f.producto_id = p.producto_id GROUP BY p.category;
        """)
        conn.commit()
        print(pd.read_sql("SELECT * FROM ventas_por_categoria ORDER BY total_amount DESC LIMIT 5;", conn).to_string(index=False))

        # 4. Window Function (o cross join participativo)
        print("\n🌍 4. Window Function: Participación % de Top 5 Estados:")
        q4 = """
        WITH rev AS ( SELECT e.ship_state, SUM(f.amount) as revenue FROM fact_ventas f JOIN dim_envio e ON f.envio_id = e.envio_id GROUP BY e.ship_state ),
             tot AS ( SELECT SUM(revenue) as g_total FROM rev )
        SELECT r.ship_state, r.revenue, ROUND((r.revenue / t.g_total) * 100, 2) as porcentaje_participacion 
        FROM rev r CROSS JOIN tot t ORDER BY r.revenue DESC LIMIT 5;
        """
        print(pd.read_sql(q4, conn).to_string(index=False))

        conn.close()
    except Exception as e:
        print(f"❌ Error DB: {e}")

if __name__ == "__main__":
    main()
