-- ============================================================================
-- SQLITE DATABASE SCHEMA (SINCRONIZADO CON CARGAR_TABLA.PY)
-- Proyecto: Sistema de Punto de Venta (POS) Modular - TOTALcapri
-- Licencia: MIT
-- ============================================================================

-- Habilitar el soporte estricto de claves foráneas
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- Tabla: categorias
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE CHECK(length(trim(nombre)) > 0),
    descripcion TEXT DEFAULT NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- Tabla: productos
-- Estructura mapeada exactamente con los campos de cargar_tabla.py
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id INTEGER NOT NULL,
    nombre TEXT NOT NULL,
    detalle TEXT DEFAULT NULL, -- Almacena descripciones u órdenes como "crush 2lx6"
    precio_venta REAL NOT NULL CHECK(precio_venta >= 0.0),
    precio_adquisicion REAL NOT NULL DEFAULT 0.0 CHECK(precio_adquisicion >= 0.0), -- Sincronizado
    stock_disponible INTEGER NOT NULL DEFAULT 0,                                   -- Sincronizado
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE RESTRICT
);

-- ----------------------------------------------------------------------------
-- Tabla: ventas (Cabecera)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total REAL NOT NULL DEFAULT 0.0,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- Tabla: detalles_ventas (Líneas de Ticket)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS detalles_ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    venta_id INTEGER NOT NULL,
    producto_id INTEGER NOT NULL,
    cantidad INTEGER NOT NULL CHECK(cantidad > 0),
    precio_unitario REAL NOT NULL CHECK(precio_unitario >= 0.0),
    costo_unitario_historico REAL NOT NULL DEFAULT 0.0, 
    total_linea REAL GENERATED ALWAYS AS (cantidad * precio_unitario) STORED,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE RESTRICT
);

-- ----------------------------------------------------------------------------
-- Índices para Optimización de Consultas e Historiales
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_detalles_venta_id ON detalles_ventas (venta_id);
CREATE INDEX IF NOT EXISTS idx_ventas_fecha ON ventas (creado_en);