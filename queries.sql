-- ============================================================
-- EJERCICIO 7: SQL Analítico sobre el Esquema Estrella
-- Estas consultas responden preguntas clave de negocio
-- ============================================================

-- 1. Consulta simple: total de ventas y cantidad de órdenes por mes
-- Hace un JOIN agrupar desde dim_tiempo
SELECT 
    t.anio, 
    t.mes, 
    SUM(f.amount) AS total_ventas, 
    COUNT(DISTINCT f.order_id) AS cantidad_ordenes
FROM fact_ventas f
JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
GROUP BY t.anio, t.mes
ORDER BY t.anio, t.mes;

-- ============================================================
-- 2. Consulta con CTE: SKU cuyas ventas del último mes 
-- disponible superan su promedio mensual histórico.
WITH ventas_mensuales_sku AS (
    SELECT 
        f.producto_id,
        p.sku,
        t.anio,
        t.mes,
        SUM(f.amount) AS venta_mes
    FROM fact_ventas f
    JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
    JOIN dim_producto p ON f.producto_id = p.producto_id
    GROUP BY f.producto_id, p.sku, t.anio, t.mes
),
promedio_historico AS (
    SELECT 
        producto_id,
        sku,
        AVG(venta_mes) AS promedio_venta_mensual
    FROM ventas_mensuales_sku
    GROUP BY producto_id, sku
),
ultimo_mes AS (
    -- Asumimos que queremos mes 6 de 2022 o el máximo dinámicamente
    SELECT 
        v.producto_id,
        v.sku,
        v.venta_mes AS venta_ultimo_mes
    FROM ventas_mensuales_sku v
    WHERE v.anio = (SELECT MAX(anio) FROM dim_tiempo)
      AND v.mes = (SELECT MAX(mes) FROM dim_tiempo WHERE anio = (SELECT MAX(anio) FROM dim_tiempo))
)
SELECT 
    u.sku,
    u.venta_ultimo_mes,
    p.promedio_venta_mensual
FROM ultimo_mes u
JOIN promedio_historico p ON u.producto_id = p.producto_id
WHERE u.venta_ultimo_mes > p.promedio_venta_mensual
ORDER BY u.venta_ultimo_mes DESC
LIMIT 20;

-- ============================================================
-- 3. Vista: ventas_por_categoria
-- Muestra amount total, qty total y ticket promedio por categoría
CREATE OR REPLACE VIEW ventas_por_categoria AS
SELECT 
    p.category,
    SUM(f.amount) AS total_amount,
    SUM(f.qty) AS total_qty,
    CASE 
        WHEN SUM(f.qty) = 0 THEN 0 
        ELSE SUM(f.amount) / SUM(f.qty) 
    END AS ticket_promedio
FROM fact_ventas f
JOIN dim_producto p ON f.producto_id = p.producto_id
GROUP BY p.category;

-- (Opcional en SQL: SELECT * FROM ventas_por_categoria ORDER BY total_amount DESC;)

-- ============================================================
-- 4. Análisis de participación usando funciones de ventana
-- Top 5 estados por revenue con su porcentaje del total
WITH revenue_estados AS (
    SELECT 
        e.ship_state,
        SUM(f.amount) AS revenue_estado
    FROM fact_ventas f
    JOIN dim_envio e ON f.envio_id = e.envio_id
    GROUP BY e.ship_state
),
total_nacional AS (
    SELECT SUM(revenue_estado) AS gran_total FROM revenue_estados
)
SELECT 
    r.ship_state,
    r.revenue_estado,
    t.gran_total,
    ROUND((r.revenue_estado / t.gran_total) * 100, 2) AS porcentaje_participacion
FROM revenue_estados r
CROSS JOIN total_nacional t
ORDER BY r.revenue_estado DESC
LIMIT 5;
