"""
Ejercicio 4 — Limpieza, transformación y carga a PostgreSQL
===========================================================
Corrige los problemas identificados en el EDA y carga
los datos a PostgreSQL (retailco_dw).
"""

import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from dotenv import load_dotenv

# ── 1. Configuración y Conexión ─────────────────────────────────────────
load_dotenv()
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "retailco_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

RUTA_CSV = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "Amazon Sale Report.csv"
)
if not os.path.exists(RUTA_CSV):
    RUTA_CSV = r"C:\Users\UsuariO\Downloads\archive\Amazon Sale Report.csv"

RUTA_SCHEMA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "schema.sql"
)

def ejecutar_schema(conn):
    """Ejecuta el script schema.sql para asegurar que las tablas existen"""
    with open(RUTA_SCHEMA, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    with conn.cursor() as cur:
        cur.execute(schema_sql)
    conn.commit()
    print("✅ Tablas creadas/recreadas a partir de schema.sql.")

def limpiar_transformar(df):
    """Aplica las reglas de negocio y corrección de calidad"""
    print(f"\n[1] Registros entrantes: {len(df)}")
    
    # a) Eliminar basura
    if 'Unnamed: 22' in df.columns:
        df = df.drop(columns=['Unnamed: 22'])
        
    # b) Duplicados
    # Criterio: Nos quedamos con el primero por Order ID y SKU. 
    original_len = len(df)
    df = df.drop_duplicates(subset=['Order ID', 'SKU'])
    print(f"[2] Duplicados eliminados: {original_len - len(df)} (Criterio: Order ID + SKU)")
    
    # c) Nulos y Tipos
    df['Amount'] = df['Amount'].fillna(0.0)
    for col in ['Status', 'fulfilled-by', 'Courier Status', 'promotion-ids']:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown')
    
    for col in ['ship-city', 'ship-state', 'ship-postal-code', 'ship-country']:
        if col in df.columns:
            df[col] = df[col].astype(str).replace('nan', 'Unknown')
            df[col] = df[col].str.replace(r'\.0$', '', regex=True)
            
    # d) Fechas y Derivadas temporales
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df = df.dropna(subset=['Date'])
    
    df['mes'] = df['Date'].dt.month
    df['trimestre'] = df['Date'].dt.quarter
    df['anio'] = df['Date'].dt.year
    df['semana_del_anio'] = df['Date'].dt.isocalendar().week.astype(int)
    df['dia'] = df['Date'].dt.day
    df['nombre_mes'] = df['Date'].dt.month_name().fillna('Desconocido')
    df['nombre_dia'] = df['Date'].dt.day_name().fillna('Desconocido')
    
    # e) Ticket promedio
    df['Qty'] = df['Qty'].fillna(0).astype(int)
    df['ticket_promedio'] = df.apply(
        lambda row: row['Amount'] / row['Qty'] if row['Qty'] > 0 else 0.0, 
        axis=1
    )
    
    print(f"[3] Registros después de limpieza: {len(df)}")
    return df


def cargar_postgresql(df, conn):
    """Carga los df. limpiados a las tablas en PostgreSQL dimensional"""
    cur = conn.cursor()
    
    # --- 1. DIM_TIEMPO ---
    print("Cargando dim_tiempo...")
    dim_tiempo_df = df[['Date', 'dia', 'mes', 'trimestre', 'anio', 'semana_del_anio', 'nombre_mes', 'nombre_dia']].drop_duplicates('Date').dropna(subset=['Date'])
    insert_tiempo = """
        INSERT INTO dim_tiempo (fecha, dia, mes, trimestre, anio, semana_del_anio, nombre_mes, nombre_dia)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (fecha) DO NOTHING RETURNING tiempo_id, fecha;
    """
    map_tiempo = {}
    for row in dim_tiempo_df.itertuples(index=False):
        cur.execute(insert_tiempo, (row.Date.date(), row.dia, row.mes, row.trimestre, row.anio, row.semana_del_anio, str(row.nombre_mes)[:20], str(row.nombre_dia)[:20]))
        res = cur.fetchone()
        if res:
            map_tiempo[res[1]] = res[0]
            
    cur.execute("SELECT fecha, tiempo_id FROM dim_tiempo;")
    for row in cur.fetchall():
        map_tiempo[row[0]] = row[1]
    print(f" -> dim_tiempo lista ({len(map_tiempo)} registros)")

    # --- 2. DIM_PRODUCTO ---
    print("Cargando dim_producto...")
    dim_producto_df = df[['SKU', 'Style', 'Category', 'Size']].drop_duplicates('SKU')
    insert_producto = """
        INSERT INTO dim_producto (sku, style, category, size)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (sku) DO NOTHING RETURNING producto_id, sku;
    """
    map_producto = {}
    for row in dim_producto_df.itertuples(index=False):
        cur.execute(insert_producto, (str(row.SKU), str(row.Style)[:100], str(row.Category)[:100], str(row.Size)[:20]))
        res = cur.fetchone()
        if res:
            map_producto[res[1]] = res[0]
    cur.execute("SELECT sku, producto_id FROM dim_producto;")
    for row in cur.fetchall():
        map_producto[row[0]] = row[1]
    print(f" -> dim_producto lista ({len(map_producto)} registros)")

    # --- 3. DIM_ENVIO ---
    print("Cargando dim_envio...")
    dim_envio_df = df[['ship-service-level', 'ship-city', 'ship-state', 'ship-postal-code', 'ship-country']].drop_duplicates()
    dim_envio_df['cache_key'] = dim_envio_df['ship-service-level'] + '|' + dim_envio_df['ship-city'] + '|' + dim_envio_df['ship-state']
    map_envio = {}
    
    insert_envio = """
        INSERT INTO dim_envio (ship_service_level, ship_city, ship_state, ship_postal_code, ship_country)
        VALUES (%s, %s, %s, %s, %s) RETURNING envio_id;
    """
    for row in dim_envio_df.itertuples(index=False, name=None):
        cur.execute(insert_envio, (str(row[0])[:100], str(row[1])[:200], str(row[2])[:200], str(row[3])[:20], str(row[4])[:10]))
        res = cur.fetchone()
        if res:
            map_envio[row[5]] = res[0]
    print(f" -> dim_envio lista ({len(map_envio)} registros)")

    # --- 4. DIM_CLIENTE ---
    print("Cargando dim_cliente...")
    dim_cliente_df = df[['B2B', 'fulfilled-by', 'Fulfilment', 'Sales Channel ']].drop_duplicates()
    dim_cliente_df['cache_key'] = dim_cliente_df['B2B'].astype(str) + '|' + dim_cliente_df['fulfilled-by'] + '|' + dim_cliente_df['Fulfilment']
    map_cliente = {}
    
    insert_cliente = """
        INSERT INTO dim_cliente (b2b, fulfilled_by, fulfilment, sales_channel)
        VALUES (%s, %s, %s, %s) RETURNING cliente_id;
    """
    for row in dim_cliente_df.itertuples(index=False, name=None):
        cur.execute(insert_cliente, (bool(row[0]), str(row[1])[:100], str(row[2])[:100], str(row[3])[:100]))
        res = cur.fetchone()
        if res:
            map_cliente[row[4]] = res[0]
    print(f" -> dim_cliente lista ({len(map_cliente)} registros)")

    # --- 5. FACT_VENTAS ---
    print("Cargando fact_ventas...")
    df['tiempo_id'] = df['Date'].dt.date.map(map_tiempo)
    df['producto_id'] = df['SKU'].map(map_producto)
    df['envio_key'] = df['ship-service-level'] + '|' + df['ship-city'] + '|' + df['ship-state']
    df['envio_id'] = df['envio_key'].map(map_envio)
    df['cliente_key'] = df['B2B'].astype(str) + '|' + df['fulfilled-by'] + '|' + df['Fulfilment']
    df['cliente_id'] = df['cliente_key'].map(map_cliente)
    
    facts_df = df.dropna(subset=['tiempo_id', 'producto_id', 'envio_id', 'cliente_id'])
    
    insert_fact = """
        INSERT INTO fact_ventas (order_id, producto_id, cliente_id, envio_id, tiempo_id, amount, qty, ticket_promedio, status, courier_status, currency, promotion_ids)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    datos_fact = [
        (
            str(row[0])[:50], int(row[1]), int(row[2]), int(row[3]), int(row[4]), 
            float(row[5]), int(row[6]), float(row[7]), 
            str(row[8])[:50], str(row[9])[:50], str(row[10])[:10], str(row[11])
        )
        for row in facts_df[['Order ID', 'producto_id', 'cliente_id', 'envio_id', 'tiempo_id', 'Amount', 'Qty', 'ticket_promedio', 'Status', 'Courier Status', 'currency', 'promotion-ids']].itertuples(index=False, name=None)
    ]
    
    cur.execute("TRUNCATE fact_ventas RESTART IDENTITY;")
    execute_batch(cur, insert_fact, datos_fact, page_size=10000)
    conn.commit()
    
    print(f" -> fact_ventas lista ({len(datos_fact)} registros cargados!)")
    
    cur.execute("SELECT count(*) FROM dim_tiempo")
    print(f"\n[✔️] Total final dim_tiempo: {cur.fetchone()[0]}")
    cur.execute("SELECT count(*) FROM dim_producto")
    print(f"[✔️] Total final dim_producto: {cur.fetchone()[0]}")
    cur.execute("SELECT count(*) FROM dim_envio")
    print(f"[✔️] Total final dim_envio: {cur.fetchone()[0]}")
    cur.execute("SELECT count(*) FROM dim_cliente")
    print(f"[✔️] Total final dim_cliente: {cur.fetchone()[0]}")
    cur.execute("SELECT count(*) FROM fact_ventas")
    print(f"[✔️] Total final fact_ventas: {cur.fetchone()[0]}")

    cur.close()


def main():
    print("=" * 60)
    print("EJERCICIO 4 — Limpieza y Carga DWH")
    print("=" * 60)
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        ejecutar_schema(conn)
        
        df = pd.read_csv(RUTA_CSV, low_memory=False)
        df_limpio = limpiar_transformar(df)
        
        cargar_postgresql(df_limpio, conn)
        
        conn.close()
    except Exception as e:
        print(f"❌ Error crítico: {str(e)}")

if __name__ == "__main__":
    main()
