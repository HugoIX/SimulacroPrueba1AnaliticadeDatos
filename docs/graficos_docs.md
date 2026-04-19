# Justificación de Gráficos (Ejercicio 5 - Power BI)

Para el análisis requerido por el director comercial, se han seleccionado los siguientes tipos de gráficos en el dashboard de Power BI (`dashboard_analisis.pbix`):

1. **Top 10 SKU por revenue → Gráfico de barras horizontales:**
   * **Justificación:** Al comparar un ranking largo (10 elementos) con nombres o códigos (SKU) que pueden ser extensos, las barras horizontales facilitan la lectura natural de los textos de izquierda a derecha. Permite ver claramente quién es el número uno.

2. **Evolución mensual de ventas → Gráfico de líneas (con anotación):**
   * **Justificación:** Los gráficos de líneas son el estándar cognitivo universal para representar variables a lo largo del tiempo. Permite a la audiencia identificar rápidamente tendencias, picos y caídas a lo largo de los meses.

3. **Ticket promedio por categoría → Gráfico de barras verticales (Columnas):**
   * **Justificación:** Dado que el número de categorías principales es bajo a moderado (T-Shirt, Kurta, Set, etc.), las barras verticales son ideales. Se comparan categorías discretas, no una serie de tiempo, y el formato de columnas proporciona una comparación clara de magnitud (ticket promedio).

4. **Revenue por canal de venta (`ship-service-level`) → Gráfico de Anillo (Doughnut):**
   * **Justificación:** El canal de servicio suele tener muy pocos valores (ej. Standard y Expedited). El gráfico de anillo es perfecto para mostrar la participación porcentual que tiene cada canal sobre el 100% del ingreso total, siendo más limpio y moderno que un gráfico de pastel tradicional.
