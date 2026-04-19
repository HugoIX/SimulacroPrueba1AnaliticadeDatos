# RetailCo - Prueba de Desempeño: Análisis E-Commerce

Este repositorio contiene la solución integral para el caso de negocio de RetailCo, abarcando desde modelado dimensional hasta visualización ejecutiva en Power BI.

## 🛠 Entorno y Reproducción

El proyecto está diseñado usando `uv` como gestor ultrarrápido de paquetes.

1. **Instalar dependencias:**
   ```bash
   uv venv
   uv pip install -r pyproject.toml
   # (O alternativamente pip install pandas psycopg2-binary python-dotenv matplotlib)
   ```

2. **Configuración (PostgreSQL):**
   * Copia `.env.example` como `.env`.
   * Edita el `.env` e inserta la contraseña en `DB_PASSWORD`.
   * Asegúrate de ubicar `Amazon Sale Report.csv` dentro de la carpeta `data/` en la raíz (crealá si no existe) o manténlo en tus Descargas (los scripts hacen un fallback automático para encontrarlo en tu PC).

3. **Ejecución (Sigue el Hilo Conductor):**
   * `python scripts/01_python_puro.py`
   * `python scripts/02_eda.py`
   * `python scripts/03_limpieza_carga.py`
   * `python scripts/04_analisis.py`
   * `python scripts/05_sql_pandas.py`

## 🧩 Estructura de Proyecto
* `/docs/`: Documentación técnica del esquema, justificación de dashboard y narrativa de negocio (storytelling).
* `/scripts/`: Flujo ETL, queries de pandas, pipeline analítico y de limpieza.
* `schema.sql` y `queries.sql`: Definición del modelo estrella (PostgreSQL) y analítica SQL avanzada con CTEs.
* `star_schema.png`: Diagrama visual de la base de datos (Data Warehouse).

## 📊 Hallazgos Principales (TL;DR)
El análisis revela una alta dependencia operativa hacia productos de ropa como *T-shirts*, con notables caídas de ingresos hacia los meses finales del periodo evaluado. Se descubrió un volumen crítico (+7k) de transacciones fallidas/canceladas que no generan ingreso, y un ticket promedio estancado porque los usuarios urbanos rara vez compran más de una unidad a la vez. Se recomienda una estrategia urgente de paquetización cruzada (cross-selling bundles).
