"""
Ejercicio 3 — EDA con Pandas
=============================
Análisis exploratorio de datos para identificar problemas de calidad
antes de cualquier análisis de negocio.

Entorno: UV (ver pyproject.toml)
Entrada: Amazon Sale Report.csv
Salida:  Resultados impresos en consola
"""

import os
import sys
import pandas as pd
import numpy as np

# ── Configuración de rutas ──────────────────────────────────────────────
RUTA_CSV = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "Amazon Sale Report.csv"
)
if not os.path.exists(RUTA_CSV):
    RUTA_CSV = r"C:\Users\UsuariO\Downloads\archive\Amazon Sale Report.csv"


def main():
    print("=" * 70)
    print("EJERCICIO 3 — EDA con Pandas: Análisis Exploratorio de Datos")
    print("=" * 70)

    # ── 1. Cargar dataset ────────────────────────────────────────────────
    df = pd.read_csv(RUTA_CSV)

    # ── 2. Shape del dataset ─────────────────────────────────────────────
    print(f"\n📐 SHAPE DEL DATASET")
    print(f"   Filas: {df.shape[0]:,}")
    print(f"   Columnas: {df.shape[1]}")

    # ── 3. Tipos de datos por columna ────────────────────────────────────
    print(f"\n📋 TIPOS DE DATOS POR COLUMNA")
    print(f"   {'Columna':<25} {'Tipo':<15} {'Ejemplo':<30}")
    print(f"   {'-'*25} {'-'*15} {'-'*30}")
    for col in df.columns:
        ejemplo = str(df[col].dropna().iloc[0])[:28] if df[col].dropna().shape[0] > 0 else "N/A"
        print(f"   {col:<25} {str(df[col].dtype):<15} {ejemplo:<30}")

    # ── 4. Porcentaje de nulos por columna ───────────────────────────────
    print(f"\n🔍 PORCENTAJE DE NULOS POR COLUMNA")
    nulos = df.isnull().sum()
    pct_nulos = (nulos / len(df) * 100).round(2)
    nulos_df = pd.DataFrame({
        "Nulos": nulos,
        "Porcentaje (%)": pct_nulos
    }).sort_values("Porcentaje (%)", ascending=False)

    print(f"   {'Columna':<25} {'Nulos':>8} {'Porcentaje':>12}")
    print(f"   {'-'*25} {'-'*8} {'-'*12}")
    for col, row in nulos_df.iterrows():
        indicador = "⚠️" if row["Porcentaje (%)"] > 5 else "  "
        print(f"   {indicador} {col:<23} {int(row['Nulos']):>8,} {row['Porcentaje (%)']:>10.2f}%")

    # ── 5. Identificar problemas de calidad de datos ─────────────────────
    print(f"\n{'='*70}")
    print("🚨 PROBLEMAS DE CALIDAD DE DATOS IDENTIFICADOS")
    print(f"{'='*70}")

    # PROBLEMA 1: Columna 'Date' como string (object) en vez de datetime
    print(f"\n❌ PROBLEMA 1: Columna 'Date' con tipo incorrecto")
    print(f"   Tipo actual: {df['Date'].dtype}")
    print(f"   Tipo esperado: datetime64")
    print(f"   Valores de ejemplo: {df['Date'].dropna().head(3).tolist()}")
    print(f"   Impacto: Imposible hacer análisis temporal (filtrar por mes,")
    print(f"   trimestre, calcular tendencias) sin convertir a datetime.")

    # PROBLEMA 2: Columna 'Amount' con valores nulos
    amount_nulos = df['Amount'].isnull().sum()
    print(f"\n❌ PROBLEMA 2: Columna 'Amount' con valores nulos")
    print(f"   Nulos encontrados: {amount_nulos:,} ({amount_nulos/len(df)*100:.2f}%)")
    # Verificar si los nulos en Amount coinciden con órdenes canceladas
    if 'Status' in df.columns:
        canceladas_sin_amount = df[df['Amount'].isnull()]['Status'].value_counts().head(5)
        print(f"   Status de órdenes sin Amount:")
        for status, count in canceladas_sin_amount.items():
            print(f"     - {status}: {count:,}")
    print(f"   Impacto: Las métricas de revenue serán imprecisas si no se")
    print(f"   manejan estos nulos correctamente.")

    # PROBLEMA 3: Columna 'Unnamed: 22' (basura)
    if 'Unnamed: 22' in df.columns:
        print(f"\n❌ PROBLEMA 3: Columna 'Unnamed: 22' (columna basura)")
        print(f"   Valores no nulos: {df['Unnamed: 22'].notna().sum()}")
        print(f"   Esta columna no contiene datos útiles y fue generada")
        print(f"   por un error en la exportación del CSV.")
        print(f"   Impacto: Añade ruido al dataset y consume memoria innecesariamente.")

    # PROBLEMA 4: Valores nulos en 'fulfilled-by'
    if 'fulfilled-by' in df.columns:
        fb_nulos = df['fulfilled-by'].isnull().sum()
        print(f"\n❌ PROBLEMA 4: Alto porcentaje de nulos en 'fulfilled-by'")
        print(f"   Nulos: {fb_nulos:,} ({fb_nulos/len(df)*100:.2f}%)")
        print(f"   Valores únicos: {df['fulfilled-by'].dropna().unique().tolist()}")
        print(f"   Impacto: Análisis de logística y fulfillment incompleto.")

    # PROBLEMA 5: Duplicados
    duplicados = df.duplicated().sum()
    duplicados_order = df.duplicated(subset=['Order ID', 'SKU', 'Qty']).sum()
    print(f"\n❌ PROBLEMA 5: Registros duplicados")
    print(f"   Duplicados exactos (todas las columnas): {duplicados:,}")
    print(f"   Duplicados por (Order ID + SKU + Qty): {duplicados_order:,}")
    print(f"   Impacto: Inflan las métricas de revenue y cantidad si no se eliminan.")

    # PROBLEMA 6: ship-postal-code como float
    if 'ship-postal-code' in df.columns:
        print(f"\n❌ PROBLEMA 6: 'ship-postal-code' con tipo numérico")
        print(f"   Tipo actual: {df['ship-postal-code'].dtype}")
        print(f"   Tipo esperado: string/object (los códigos postales son")
        print(f"   identificadores, no números — no se deben sumar ni promediar)")
        print(f"   Ejemplo: {df['ship-postal-code'].dropna().head(3).tolist()}")
        print(f"   Impacto: Se podrían perder ceros iniciales y la agrupación")
        print(f"   geográfica sería incorrecta.")

    # PROBLEMA 7: Valores imposibles en Qty
    if 'Qty' in df.columns:
        qty_negativos = (df['Qty'] < 0).sum()
        qty_cero = (df['Qty'] == 0).sum()
        print(f"\n❌ PROBLEMA 7: Valores sospechosos en 'Qty'")
        print(f"   Qty = 0: {qty_cero:,}")
        print(f"   Qty < 0: {qty_negativos:,}")
        print(f"   Impacto: Qty=0 genera división por cero al calcular ticket_promedio.")

    # ── 6. Estadísticas descriptivas ─────────────────────────────────────
    print(f"\n{'='*70}")
    print("📊 ESTADÍSTICAS DESCRIPTIVAS — COLUMNAS NUMÉRICAS CLAVE")
    print(f"{'='*70}")

    columnas_numericas = ['Qty', 'Amount']
    existentes = [c for c in columnas_numericas if c in df.columns]

    if existentes:
        stats = df[existentes].describe()
        print(f"\n{stats.to_string()}")

        # Agregar información adicional
        for col in existentes:
            print(f"\n   {col}:")
            print(f"     Mediana: {df[col].median():,.2f}")
            print(f"     Moda: {df[col].mode().iloc[0] if not df[col].mode().empty else 'N/A'}")
            print(f"     Asimetría (skewness): {df[col].skew():.4f}")
            print(f"     Curtosis: {df[col].kurtosis():.4f}")

    # ── 7. Resumen de categorías ─────────────────────────────────────────
    if 'Category' in df.columns:
        print(f"\n📦 DISTRIBUCIÓN POR CATEGORÍA")
        cat_dist = df['Category'].value_counts()
        for cat, count in cat_dist.items():
            pct = count / len(df) * 100
            barra = "█" * int(pct / 2)
            print(f"   {cat:<20} {count:>8,} ({pct:>5.1f}%) {barra}")

    if 'Status' in df.columns:
        print(f"\n📋 DISTRIBUCIÓN POR STATUS")
        status_dist = df['Status'].value_counts()
        for status, count in status_dist.items():
            pct = count / len(df) * 100
            print(f"   {status:<25} {count:>8,} ({pct:>5.1f}%)")

    print(f"\n{'='*70}")
    print("✅ Ejercicio 3 (EDA) completado exitosamente.")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
