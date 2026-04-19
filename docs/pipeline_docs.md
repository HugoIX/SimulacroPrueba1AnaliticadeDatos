# Documentación del Pipeline (Ejercicio 6)

## ¿Este proceso es ETL o ELT? ¿Por qué?
El proceso que hemos diseñado es principalmente **ETL (Extract, Transform, Load)**.
Esto se debe a que las reglas de negocio (limpieza de nulos, eliminación de duplicados, corrección de tipos de fecha) se aplican enteramente en memoria usando Python/Pandas (`Transform`) antes de enviar los datos finales a la base de datos (`Load`). En un esquema ELT típico moderno, los datos se cargarían "crudos" (RAW) directamente a un Data Warehouse o Data Lake, y usaríamos herramientas propias de SQL (dbt, por ejemplo) para transformarlos dentro de la misma capa de almacenamiento.

## ¿Qué cambiaría en el diseño si los datos llegaran en streaming en lugar de archivos CSV?
Si los datos llegaran en streaming (por ejemplo, vía Apache Kafka, AWS Kinesis o Pub/Sub):
1. **Sustitución de Pandas:** Pandas procesa datos en bloques finitos (batch). Lo cambiaríamos por un framework de stream processing como Apache Spark Structured Streaming, Apache Flink, o Kafka Streams.
2. **Transformación Continua:** En vez de que el pipeline se ejecute "una vez cada 24 hrs", estaría perpetuamente encendido, capturando micro-batches (eventos) y haciendo upserts inmediatos a la base de datos.
3. **Manejo de estados (Windowing):** Las agregaciones de ticket promedio o ventas diarias ya no se harían en un solo bloque, sino gestionando ventanas temporales (Tumbling/Sliding) previendo eventos retrasados (Late Arriving Data).

## ¿Qué herramienta usarías para orquestar este pipeline en producción y por qué?
Usaría **Apache Airflow** o **Prefect**.
* **Apache Airflow:** Es el estándar de facto para la orquestación Batch. Permite definir la secuencia Extracción -> Transformación -> Carga como un DAG (Grafo Dirigido Acíclico) en Python puro. Facilita enormemente el manejo de reintentos (retries) si la base de datos cae o el archivo CSV se demora, y posee dashboards formidables e integración fácil para lanzar alertas a Slack/Email si el pipeline falla.
