# Reporte de Calidad de Datos (EDA)

Tras realizar la exploración de datos sobre el dataset `Amazon Sale Report.csv` (~128,975 registros, 24 columnas), se identificaron problemas críticos que deben ser abordados antes de insertar los datos en el esquema estrella.

## Problemas de Calidad Identificados

### 1. Columna `Date` con tipo de dato incorrecto
- **Problema:** La columna `Date` se detecta como tipo `object` (string) en lugar de `datetime64`.
- **Impacto potencial:** Es imposible realizar análisis temporales (ventas por mes, agrupación por trimestre, detección de estacionalidad). Esta columna es el eje principal para poblar la `dim_tiempo` del Data Warehouse.

### 2. Valores nulos en columna `Amount`
- **Problema:** Existen ~7,795 valores nulos (approx. 6%) en la columna que representa el valor de la venta.
- **Impacto potencial:** Las sumas totales de ingresos (revenue) serían incorrectas o arrojarían errores en los cálculos. Tras análisis, la gran mayoría de estos registros corresponden a órdenes canceladas. Dejarlos como nulos o convertirlos en 0 dependerá de la decisión de limpieza.

### 3. Columna basura `Unnamed: 22`
- **Problema:** Existe una columna llamada `Unnamed: 22` compuesta en gran medida por valores vacíos o malformados debido a un error de deliminación en el CSV original.
- **Impacto potencial:** Agrega ruido innecesario, consume memoria extra durante el procesamiento en Pandas y no aporta ningún valor al modelo dimensional.

### 4. Valores imposibles y ceros en `Qty`
- **Problema:** Hay múltiples registros donde la cantidad vendida (`Qty`) es 0.
- **Impacto potencial:** Al momento de calcular el indicador `ticket_promedio` (`Amount` / `Qty`), surgirán errores matemáticos críticos (división por cero). Adicionalmente, una venta con Qty 0 es lógicamente anómala y generalmente refiere a intentos fallidos o cancelaciones.

### 5. Duplicidad de registros
- **Problema:** Se encontraron filas duplicadas temporalmente bajo el mismo `Order ID` y `SKU`.
- **Impacto potencial:** Duplica de manera ficticia el ingreso y reduce la fiabilidad de toda la cuenta de resultados en el dashboard directivo. Deben descartarse mediante una regla de deduplicación explícita (manteniendo el primer registro, por ejemplo).

### 6. Tipo incorrecto en localizaciones geográficas (`ship-postal-code`)
- **Problema:** La columna `ship-postal-code` se interpreta a veces como numérica (float).
- **Impacto potencial:** Se pierden los ceros a la izquierda (ej. `01234` se vuelve `1234`), lo cual vuelve imposible el cruce de datos posterior con catálogos geográficos formales. Su tipo correcto debe ser siempre texto/cadena.

---

## ¿Qué columnas tienen el tipo de dato incorrecto y por qué es crítico?

Las dos columnas con tipos incorrectos más graves son:

**1. `Date` (está en String, debe ser Datetime):**
Es crítico porque el modelo de datos cuenta con una `dim_tiempo` que descompone la fecha en mes, día, trimestre y año. Si la fuente de datos viene como texto sin formato estándar garantizado, las funciones de fecha en SQL o Pandas fallarán, rompiendo la trazabilidad temporal del ingreso.

**2. `ship-postal-code` (está en Float, debe ser String/Varchar):**
Es crítico porque es una variable **categórica**, no cuantitativa. Sumar, multiplicar o promediar un código postal no tiene sentido analítico. Al tratarlo como numérico en Pandas o PostgreSQL, se borran ceros importantes, perdiendo la integridad del código real de zona de envío.
