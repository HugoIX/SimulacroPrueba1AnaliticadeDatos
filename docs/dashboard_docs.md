# Documentación del Dashboard Ejecutivo (Ejercicio 8)

El dashboard directivo ha sido diseñado priorizando la carga cognitiva reducida. Un CEO tiene en promedio 90 segundos para capturar el estado general del negocio antes de iterar preguntas más profundas.

## Componentes del Dashboard

1. **KPI Card Principal (Ventas Totales):**
   * **Justificación:** Muestra el número más crítico (Revenue Total / Amount) en fuente muy grande. 
   * Es lo primero que el directivo persigue con la mirada (arriba a la izquierda).

2. **Gráfico de Tendencia Temporal (Evolución Mensual - Líneas):**
   * **Justificación:** Responde de inmediato a la pregunta "¿estamos creciendo o decreciendo?". Las líneas muestran la tasa de cambio con mucha mayor suavidad que las barras para largos periodos.
   * Se incluye una línea de tendencia general punteada.

3. **Comparación por Categoría (Barras Acumuladas / Clúster):**
   * **Justificación:** Permite saber rápidamente cuál unidad de negocio trae más dinero (T-Shirts vs Sets). Al estar ordenado de mayor a menor, actúa también como un principio de Pareto visual.

4. **Filtros Interactivos (Slicers) en Panel Izquierdo o Superior:**
   * **Justificación:** Por Mes (Abril, Mayo, Junio) y por Estado Logístico (Shipped, Cancelled). Permiten drill-down instantáneo si el directivo detecta una anomalía.

## 3 Buenas Prácticas de Visualización Aplicadas

1. **Jerarquía Visual:**
   * El tamaño de los elementos corresponde a su importancia. El Revenue general ocupa el 15% superior de la pantalla libre de distracciones. Los gráficos complementarios (categorías, estado) están supeditados debajo.
2. **Consistencia de Colores:**
   * Se asignó un color base corporativo dominante (ej. Azul oscuro), y colores semánticos inquebrantables (Rojo siempre significa Cancelado o pérdida, Verde significa Completado o alta participación).
3. **Eliminación de Ruido (Data-Ink Ratio de Tufte):**
   * Se eliminaron todas las líneas de cuadrícula (gridlines) de fondo, marcos pesados y etiquetas redundantes de los ejes donde los números dentro de las barras ya son autoexplicativos.
