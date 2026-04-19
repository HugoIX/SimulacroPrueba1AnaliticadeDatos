# Modelado de Datos — RetailCo Data Warehouse

## 1. ¿Por qué se eligió un esquema estrella y no una tabla plana o un esquema copo de nieve?

### Tabla plana (desnormalizada)
Una tabla plana almacena todos los datos en una sola tabla sin ninguna normalización. Si bien es simple de entender, presenta serios problemas para análisis:

- **Redundancia masiva**: Información como la categoría del producto o la ciudad de envío se repite en cada fila, desperdiciando espacio de almacenamiento.
- **Inconsistencia de datos**: Al actualizar un dato (ej: corregir el nombre de una ciudad), hay que modificar miles de filas, con riesgo de inconsistencias.
- **Rendimiento degradado**: Las consultas analíticas sobre una tabla con 128K+ filas y 24 columnas son más lentas que sobre un modelo normalizado con JOINs optimizados.

### Esquema copo de nieve (snowflake)
El esquema copo de nieve normaliza las dimensiones en sub-dimensiones. Por ejemplo, `dim_envio` se dividiría en `dim_ciudad`, `dim_estado`, `dim_pais`. Aunque reduce redundancia:

- **Complejidad excesiva**: Requiere múltiples JOINs para una consulta simple, lo que dificulta la escritura de queries y el mantenimiento.
- **Rendimiento inferior**: Más JOINs significa más tiempo de ejecución. En un entorno analítico donde la velocidad de lectura es prioritaria, esto es contraproducente.
- **Sobreingeniería para este caso**: Con un dataset de ~129K filas y dimensiones relativamente pequeñas, la normalización adicional no aporta beneficios significativos.

### ¿Por qué esquema estrella?
El esquema estrella es el estándar de la industria para Data Warehouses analíticos porque:

1. **Simplicidad**: Cada dimensión se conecta directamente a la tabla de hechos con un solo JOIN, facilitando la escritura de consultas.
2. **Rendimiento optimizado para lectura**: Las bases OLAP priorizan la velocidad de lectura sobre la escritura. El esquema estrella minimiza los JOINs necesarios.
3. **Compatibilidad con herramientas BI**: Power BI, Tableau y otras herramientas de visualización están diseñadas para trabajar con esquemas estrella de forma nativa.
4. **Escalabilidad analítica**: Permite agregar nuevas dimensiones sin modificar la estructura existente.
5. **Desnormalización controlada**: Cada dimensión contiene atributos relacionados en una sola tabla, evitando la redundancia de la tabla plana pero sin la complejidad del copo de nieve.

---

## 2. ¿Qué diferencia hay entre una base OLTP y una base OLAP, y por qué RetailCo necesita ambas?

| Característica | OLTP (Online Transaction Processing) | OLAP (Online Analytical Processing) |
|---|---|---|
| **Propósito** | Procesar transacciones del día a día | Analizar datos históricos para tomar decisiones |
| **Operaciones** | INSERT, UPDATE, DELETE frecuentes | SELECT complejos con agregaciones (SUM, AVG, COUNT) |
| **Modelo de datos** | Normalizado (3FN) para evitar redundancia | Desnormalizado (estrella/copo) para rendimiento de lectura |
| **Usuarios** | Sistemas operativos, cajeros, apps | Analistas, gerentes, directores |
| **Volumen por operación** | Pocas filas (1 orden a la vez) | Miles/millones de filas (análisis de tendencias) |
| **Tiempo de respuesta** | Milisegundos (transacciones rápidas) | Segundos a minutos (queries complejos aceptables) |
| **Ejemplo en RetailCo** | Registrar una nueva orden de compra | ¿Cuál fue el revenue total del Q3 por categoría? |

### ¿Por qué RetailCo necesita ambas?

- **OLTP**: RetailCo necesita un sistema transaccional para registrar cada venta en tiempo real, actualizar inventario, procesar pagos y gestionar envíos. Sin esto, la operación diaria no funciona.
- **OLAP**: El equipo directivo necesita responder preguntas de negocio como "¿qué categoría lidera en ventas?", "¿cuál es la tendencia mensual?" o "¿qué estado genera más revenue?". Hacer estas consultas directamente sobre la base OLTP degradaría el rendimiento del sistema transaccional y pondría en riesgo la operación.

La separación OLTP → ETL → OLAP permite que cada sistema se optimice para su propósito sin interferir con el otro.

---

## 3. ¿Qué columnas del dataset original quedaron fuera del modelo y por qué?

| Columna excluida | Razón de exclusión |
|---|---|
| `index` | Columna de índice autogenerada del CSV, sin valor analítico. Cada tabla tiene su propia PK con `SERIAL`. |
| `Style` | Se incluyó en `dim_producto`. **No se excluyó.** |
| `ASIN` | Es un identificador específico de Amazon (Amazon Standard Identification Number). Se consideró incluirlo en `dim_producto` pero es redundante con `SKU` para efectos analíticos del negocio. Sin embargo, **se decidió omitirlo** del modelo final porque no aporta a las preguntas de negocio de RetailCo y es específico de un marketplace. |
| `Unnamed: 22` | Columna completamente vacía/basura generada por el CSV. No contiene datos útiles. |
| `promotion-ids` | Se mantuvo como campo de texto en `fact_ventas` para referencia, pero no se creó una dimensión separada de promociones porque los IDs son cadenas largas sin estructura jerárquica clara. En una iteración futura se podría crear `dim_promocion`. |

### Decisiones de diseño sobre columnas incluidas

- **`status` y `courier_status`**: Se incluyeron en `fact_ventas` (no como dimensión) porque son atributos del estado de la transacción, no características descriptivas estables. En un modelo más maduro, podrían convertirse en una `dim_estado_orden`.
- **`currency`**: Se mantuvo en `fact_ventas` como referencia. Al ser mayoritariamente `INR`, no justifica una dimensión separada.
- **`B2B`, `fulfilled_by`, `fulfilment`, `Sales Channel`**: Se agruparon en `dim_cliente` como proxy del perfil de compra, ya que el dataset no contiene datos personales del comprador.
