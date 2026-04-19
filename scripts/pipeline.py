"""
Ejercicio 6 — Pipeline ETL estructurado
Demuestra la parametrización de un pipeline modular: Extraer, Transformar, Cargar
"""

import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from dotenv import load_dotenv

load_dotenv()

def extraer(ruta_csv):
    """Fase 1: Extraer (E)"""
    print(f"\n[1/3] EXTRAER: Leyendo archivo desde {ruta_csv}...")
    try:
        df = pd.read_csv(ruta_csv, low_memory=False)
        print(f" -> Registros entrantes: {len(df)}")
        return df
    except Exception as e:
        print(f"❌ Error al extraer: {e}")
        return None

def transformar(df):
    """Fase 2: Transformar (T)"""
    print(f"[2/3] TRANSFORMAR: Limpiando y unificando datos...")
    
    if 'Unnamed: 22' in df.columns:
        df = df.drop(columns=['Unnamed: 22'])
        
    original = len(df)
    df = df.drop_duplicates(subset=['Order ID', 'SKU'])
    print(f" -> Duplicados removidos: {(original - len(df))}")
    
    df['Amount'] = df['Amount'].fillna(0.0)
    for col in ['Status', 'fulfilled-by', 'Courier Status', 'promotion-ids']:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown')
            
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df = df.dropna(subset=['Date'])
    
    df['Qty'] = df['Qty'].fillna(0).astype(int)
    print(f" -> Registros limpios listos para cargar: {len(df)}")
    return df

def cargar(df, conn):
    """Fase 3: Cargar (L)"""
    print(f"[3/3] CARGAR: Realizando UPSERT en base de datos stg_ventas...")
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stg_ventas (
            order_id VARCHAR(100),
            sku VARCHAR(100),
            amount DECIMAL(12,2),
            qty INT,
            PRIMARY KEY (order_id, sku)
        )
    """)
    
    # On conflict we DO NOTHING to satisfy the "si un registro existe, no lo duplica"
    insert_query = """
        INSERT INTO stg_ventas (order_id, sku, amount, qty)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (order_id, sku) DO NOTHING;
    """
    
    datos = [
        (str(row._1), str(row.SKU), float(row.Amount), int(row.Qty))
        for row in df[['Order ID', 'SKU', 'Amount', 'Qty']].itertuples(index=False)
    ]
    
    execute_batch(cur, insert_query, datos, page_size=10000)
    conn.commit()
    cur.close()
    
    print(f" -> Registros procesados en la tabla stg_ventas.")

def main():
    print("=" * 60)
    print("EJERCICIO 6 — Ejecutando Pipeline de Datos ETL")
    print("=" * 60)
    
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "Amazon Sale Report.csv")
    if not os.path.exists(ruta):
        ruta = r"C:\Users\UsuariO\Downloads\archive\Amazon Sale Report.csv"
        
    df = extraer(ruta)
    if df is not None:
        df_limpio = transformar(df)
        
        try:
            conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=os.getenv("DB_PORT", "5432"),
                database=os.getenv("DB_NAME", "retailco_dw"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD")
            )
            cargar(df_limpio, conn)
            conn.close()
            print("\n✅ PIPELINE FINALIZADO CON ÉXITO")
        except Exception as e:
            print(f"❌ Error crítico de guardado: {e}")

if __name__ == "__main__":
    main()
