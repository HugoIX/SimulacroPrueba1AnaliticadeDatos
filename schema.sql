-- ============================================================
-- RetailCo — Esquema Estrella para Data Warehouse
-- Base de datos: retailco_dw
-- Motor: PostgreSQL 18
-- Autor: Analista de Datos Jr
-- ============================================================

-- Eliminar tablas si existen (en orden correcto por dependencias)
DROP TABLE IF EXISTS fact_ventas CASCADE;
DROP TABLE IF EXISTS dim_producto CASCADE;
DROP TABLE IF EXISTS dim_cliente CASCADE;
DROP TABLE IF EXISTS dim_envio CASCADE;
DROP TABLE IF EXISTS dim_tiempo CASCADE;

-- ============================================================
-- DIMENSIÓN: dim_tiempo
-- Contiene la descomposición temporal de cada fecha de venta.
-- Permite análisis por día, semana, mes, trimestre y año.
-- ============================================================
CREATE TABLE dim_tiempo (
    tiempo_id       SERIAL PRIMARY KEY,
    fecha           DATE        NOT NULL UNIQUE,
    dia             INT         NOT NULL,       -- Día del mes (1-31)
    mes             INT         NOT NULL,       -- Mes del año (1-12)
    trimestre       INT         NOT NULL,       -- Trimestre (1-4)
    anio            INT         NOT NULL,       -- Año (e.g. 2022)
    semana_del_anio INT         NOT NULL,       -- Semana ISO del año (1-53)
    nombre_mes      VARCHAR(20) NOT NULL,       -- Nombre del mes (Enero, Febrero...)
    nombre_dia      VARCHAR(20) NOT NULL        -- Nombre del día (Lunes, Martes...)
);

-- ============================================================
-- DIMENSIÓN: dim_producto
-- Identifica cada producto por su SKU, estilo, categoría y talla.
-- ============================================================
CREATE TABLE dim_producto (
    producto_id     SERIAL PRIMARY KEY,
    sku             VARCHAR(100)  NOT NULL UNIQUE,
    style           VARCHAR(100),               -- Código de estilo del producto
    category        VARCHAR(100),               -- Categoría (T-shirt, Kurta, Set, etc.)
    size            VARCHAR(20)                  -- Talla (S, M, L, XL, XXL, Free, etc.)
);

-- ============================================================
-- DIMENSIÓN: dim_cliente
-- Información del tipo de compra y canal.
-- El dataset no tiene datos personales del cliente, pero sí
-- información sobre el tipo de transacción (B2B) y fulfillment.
-- ============================================================
CREATE TABLE dim_cliente (
    cliente_id      SERIAL PRIMARY KEY,
    b2b             BOOLEAN,                    -- ¿Es venta Business-to-Business?
    fulfilled_by    VARCHAR(100),               -- Entidad que cumple el pedido (Easy Ship, etc.)
    fulfilment      VARCHAR(100),               -- Método de cumplimiento (Amazon, Merchant)
    sales_channel   VARCHAR(100)                -- Canal de venta (Amazon.in, Non-Amazon, etc.)
);

-- ============================================================
-- DIMENSIÓN: dim_envio
-- Información geográfica y logística del envío.
-- ============================================================
CREATE TABLE dim_envio (
    envio_id            SERIAL PRIMARY KEY,
    ship_service_level  VARCHAR(100),           -- Nivel de servicio (Standard, Expedited)
    ship_city           VARCHAR(200),           -- Ciudad de destino
    ship_state          VARCHAR(200),           -- Estado/Departamento de destino
    ship_postal_code    VARCHAR(20),            -- Código postal
    ship_country        VARCHAR(10)             -- País (IN = India, etc.)
);

-- ============================================================
-- TABLA DE HECHOS: fact_ventas
-- Contiene las métricas numéricas del negocio y las llaves
-- foráneas hacia cada dimensión.
-- ============================================================
CREATE TABLE fact_ventas (
    venta_id        SERIAL PRIMARY KEY,
    order_id        VARCHAR(50)     NOT NULL,   -- Identificador original de la orden
    producto_id     INT             NOT NULL REFERENCES dim_producto(producto_id),
    cliente_id      INT             NOT NULL REFERENCES dim_cliente(cliente_id),
    envio_id        INT             NOT NULL REFERENCES dim_envio(envio_id),
    tiempo_id       INT             NOT NULL REFERENCES dim_tiempo(tiempo_id),
    amount          DECIMAL(12,2),              -- Monto total de la venta
    qty             INT,                        -- Cantidad de unidades vendidas
    ticket_promedio DECIMAL(12,2),              -- amount / qty (con manejo de div/0)
    status          VARCHAR(50),                -- Estado de la orden
    courier_status  VARCHAR(50),                -- Estado del courier
    currency        VARCHAR(10),                -- Moneda de la transacción
    promotion_ids   TEXT                        -- IDs de promociones aplicadas
);

-- ============================================================
-- ÍNDICES para optimizar consultas analíticas
-- ============================================================

-- Índice en fact_ventas sobre la llave foránea de tiempo (consultas por fecha)
CREATE INDEX idx_fact_ventas_tiempo_id ON fact_ventas(tiempo_id);

-- Índice en fact_ventas sobre producto para JOINs frecuentes
CREATE INDEX idx_fact_ventas_producto_id ON fact_ventas(producto_id);

-- Índice en fact_ventas sobre order_id para búsquedas y deduplicación
CREATE INDEX idx_fact_ventas_order_id ON fact_ventas(order_id);

-- Índice en fact_ventas sobre envío para análisis geográfico
CREATE INDEX idx_fact_ventas_envio_id ON fact_ventas(envio_id);

-- Índice compuesto para consultas de revenue por tiempo y producto
CREATE INDEX idx_fact_ventas_tiempo_producto ON fact_ventas(tiempo_id, producto_id);
