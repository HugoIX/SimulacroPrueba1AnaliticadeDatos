"""
Ejercicio 2 — Python puro: Carga inicial y validación
=====================================================
Lee el CSV usando solo el módulo csv de Python (sin Pandas, sin librerías externas).
Demuestra comprensión de las estructuras de datos fundamentales de Python.

Archivo de entrada: Amazon Sale Report.csv
Archivo de salida:  outputs/ordenes_filtradas.csv
"""

import csv
import os
from collections import Counter

# ── Configuración de rutas ──────────────────────────────────────────────
# Ruta relativa al CSV (se espera ejecutar desde la raíz del proyecto)
RUTA_CSV = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "Amazon Sale Report.csv"
)
# Fallback: ruta absoluta original de descarga
if not os.path.exists(RUTA_CSV):
    RUTA_CSV = r"C:\Users\UsuariO\Downloads\archive\Amazon Sale Report.csv"

RUTA_SALIDA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "outputs",
    "ordenes_filtradas.csv"
)


def main():
    # ── 1. Leer CSV con módulo csv → lista de diccionarios ──────────────
    print("=" * 60)
    print("EJERCICIO 2 — Python puro: Carga inicial y validación")
    print("=" * 60)

    datos = []
    with open(RUTA_CSV, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            datos.append(fila)

    total_filas = len(datos)
    print(f"\n✅ Archivo leído exitosamente.")
    print(f"   Total de registros: {total_filas:,}")
    print(f"   Columnas: {list(datos[0].keys()) if datos else 'N/A'}")

    # ── 2. Calcular total de ventas (Amount) con comprensión de listas ──
    # Usamos try/except para manejar valores no numéricos
    errores_amount = 0
    ventas_validas = []

    for registro in datos:
        try:
            valor = float(registro.get("Amount", "0") or "0")
            ventas_validas.append(valor)
        except (ValueError, TypeError):
            errores_amount += 1

    total_ventas = sum(ventas_validas)

    # Equivalente con list comprehension (para demostrar el concepto):
    # total_ventas = sum([
    #     float(r["Amount"]) for r in datos
    #     if r.get("Amount") and r["Amount"].strip()
    # ])

    print(f"\n📊 Total de ventas (Amount): {total_ventas:,.2f}")
    print(f"   Registros con Amount válido: {len(ventas_validas):,}")
    print(f"   Registros con Amount no numérico/vacío: {errores_amount:,}")

    # ── 3. Top 5 productos (SKU) con mayor cantidad vendida (Qty) ───────
    # Usamos collections.Counter para eficiencia (sin loops innecesarios)
    qty_por_sku = Counter()
    errores_qty = 0

    for registro in datos:
        try:
            sku = registro.get("SKU", "").strip()
            qty = int(float(registro.get("Qty", "0") or "0"))
            if sku:
                qty_por_sku[sku] += qty
        except (ValueError, TypeError):
            errores_qty += 1

    top_5_sku = qty_por_sku.most_common(5)

    print(f"\n🏆 Top 5 SKU por cantidad vendida (Qty):")
    print(f"   {'Rank':<6} {'SKU':<30} {'Qty Total':>10}")
    print(f"   {'-'*6} {'-'*30} {'-'*10}")
    for i, (sku, qty) in enumerate(top_5_sku, 1):
        print(f"   {i:<6} {sku:<30} {qty:>10,}")

    # ── 4. Escribir ordenes_filtradas.csv ────────────────────────────────
    # Solo columnas: Order ID, SKU, Amount, Qty
    columnas_salida = ["Order ID", "SKU", "Amount", "Qty"]

    # Crear directorio de salida si no existe
    os.makedirs(os.path.dirname(RUTA_SALIDA), exist_ok=True)

    registros_escritos = 0
    with open(RUTA_SALIDA, mode="w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas_salida, extrasaction="ignore")
        escritor.writeheader()
        for registro in datos:
            fila_filtrada = {col: registro.get(col, "") for col in columnas_salida}
            escritor.writerow(fila_filtrada)
            registros_escritos += 1

    print(f"\n💾 Archivo escrito: {RUTA_SALIDA}")
    print(f"   Columnas: {columnas_salida}")
    print(f"   Registros escritos: {registros_escritos:,}")
    print(f"\n{'='*60}")
    print("✅ Ejercicio 2 completado exitosamente.")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
