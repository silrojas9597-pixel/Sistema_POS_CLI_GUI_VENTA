# Sistema de Punto de Venta (POS) Modular v2.0.6

Sistema de gestión comercial modular implementado en Python con soporte para **interfaz por consola (CLI)** e **interfaz gráfica (GUI)**. Cada módulo es independiente y es orquestado por un script central (`central.py`).

## 🏗️ Estructura de Carpetas

```
Sistema/
├── central.py                    # 🎯 ORQUESTADOR MAESTRO - Punto de entrada principal
├── datos.db                      # 💾 Base de datos SQLite (se genera automáticamente)
├── datos.sql                     # 📋 Esquema SQL - Tablas y definiciones iniciales
├── requirements.txt              # 📦 Dependencias del proyecto
├── instrucciones.txt             # 📖 Reglas y estándares de desarrollo
├── comandos.txt                  # 🖨️ Comandos útiles del sistema
├── README.md                     # 📚 Este archivo
│
├── src/                          # 📁🔧 MÓDULOS CORE - Persistencia de datos
│   ├── __init__.py
│   ├── crear_tabla.py            # CREATE TABLE - Inicializa estructuras DB
│   ├── cargar_tabla.py           # INSERT - Carga productos al inventario
│   ├── leer_tabla.py             # SELECT - Consulta registros con filtros
│   ├── editar_tabla.py           # UPDATE - Modifica registros existentes
│   ├── eliminar_tabla.py         # DELETE/DROP - Elimina registros o tablas
│   └── informes.py               # 📊 Generación de reportes (diario, semanal, mensual)
│
├── pos_cli/                      # 📁💻 TERMINAL DE CONSOLA - Interfaz de línea de comandos
│   ├── __init__.py
│   ├── menu_ventas.py            # Bucle principal de menú y flujo de ventas
│   ├── interfaz_cli.py           # Puente entre CLI y núcleo (src/)
│   ├── transacciones_db.py       # Persistencia local de ventas (cabecera, detalles, stock)
│   ├── historial_ventas.py       # Auditoría y consulta de transacciones históricas
│   └── random_ventas.py          # Utilidades para generación de datos de prueba
│
├── pos_gui/                      # 📁🖥️ INTERFAZ GRÁFICA - Entorno visual con Tkinter
│   ├── __init__.py
│   ├── menu_gui.py               # Ventana principal y navegación lateral
│   ├── interfaz_gui.py           # Puente entre GUI y núcleo (src/)
│   ├── modulo_ventas.py          # Panel de caja POS (carrito, búsqueda, facturación)
│   ├── modulo_historial.py       # Panel de auditoría de ventas
│   ├── modulo_informes.py        # Panel de reportes y análisis
│   ├── modulo_caja.py            # Herramientas de gestión de caja
│   ├── estilos.py                # 🎨 Paleta de colores, fuentes y constantes de diseño
│   └── menu_gui.py               # Controlador principal de la interfaz gráfica
│
├── gui/                          # 📁 (Módulo heredado - Tabla de datos ejecutado de forma independiente)
│   ├── __init__.py
│   ├── interfaz_principal.py
│   ├── widgets_render.py
│   └── controlador_gui.py
│
└── informes/                     # 📁 Repositorio automático de reportes generados
    ├── info_diario/              # Reportes y cierre diario (JSON)
    ├── info_semanal/             # Reportes semanales (JSON)
    ├── info_mensual/             # Reportes mensuales (JSON)
    └── info_personalizado/       # Reportes bajo demanda (JSON)
```

## 🚀 Requisitos y Configuración

### 1. Entorno Virtual Python
Para mantener las dependencias aisladas, se requiere un entorno virtual:

```bash
# Crear entorno virtual
python -m venv .venv

# Activar en Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Activar en Windows (CMD)
.venv\Scripts\activate.bat

# Activar en Linux/macOS
source .venv/bin/activate
```

### 2. Instalar Dependencias
```bash
pip install -r requirements.txt
```

**Dependencias principales:**
- `tkinter` - Interfaz gráfica (incluida en Python estándar)
- `colorama` - Colores en consola
- `sqlite3` - Base de datos (incluida en Python estándar)

### 3. Base de Datos
- **Archivo principal:** `datos.db` (se crea automáticamente)
- **Schema:** `datos.sql` (definiciones de tablas)
- Se inicializa automáticamente al ejecutar `central.py` por primera vez

## 📖 Descripción de Módulos

### 🔧 Core (`src/`)
| Módulo | Función |
|--------|---------|
| `crear_tabla.py` | Inicializa tablas SQLite desde `datos.sql` |
| `cargar_tabla.py` | Inserta nuevos productos en el inventario |
| `leer_tabla.py` | Consulta productos (por ID, nombre, todos) con soporte a búsquedas |
| `editar_tabla.py` | Actualiza atributos de productos (precio, stock, etc.) |
| `eliminar_tabla.py` | Elimina registros individuales o tablas completas |
| `informes.py` | Genera reportes en JSON (diario, semanal, mensual) |

### 💻 Interfaz CLI (`pos_cli/`)
| Módulo | Función |
|--------|---------|
| `menu_ventas.py` | Menú principal y bucle operativo de la terminal |
| `interfaz_cli.py` | Traductor entre CLI y módulos `src/` |
| `transacciones_db.py` | **Maneja inserciones de ventas Y DESCUENTO DE STOCK** ✅ |
| `historial_ventas.py` | Consulta y auditoría de transacciones pasadas |
| `random_ventas.py` | Generador de datos de prueba y ventas simuladas |

### 🖥️ Interfaz GUI (`pos_gui/`)
| Módulo | Función |
|--------|---------|
| `menu_gui.py` | Ventana raíz, barra lateral de navegación y orquestación |
| `interfaz_gui.py` | Puente (traductor) entre GUI y módulos `src/` |
| `modulo_ventas.py` | Panel de caja: búsqueda de productos, carrito, facturación |
| `modulo_historial.py` | Auditoría visual de ventas realizadas |
| `modulo_informes.py` | Visualización de reportes y análisis |
| `modulo_caja.py` | Herramientas de cierre y gestión de caja |
| `estilos.py` | Configuración centralizada: colores, fuentes, dimensiones |

## 🎯 Flujo de Operación

### Iniciar el Sistema
```powershell
# Desde PowerShell (en la raíz del proyecto)
python central.py
```

### Menú Principal
```
[1] Inicializar Base de Datos       - Crea tablas y estructuras
[2] Cargar Productos                - Interfaz para agregar artículos al inventario
[3] Consultar Productos             - Buscar y visualizar catálogo
[4] Editar Producto                 - Modificar datos existentes
[5] Eliminar Registro               - Remover artículos o tablas
[6] Sistema de Ventas CLI           - Terminal de facturación por consola
[7] Historial de Ventas (CLI)       - Auditoría de transacciones
[8] Interfaz Gráfica (GUI)          - Sistema POS visual con Tkinter
[9] Generar Informes                - Reportes analíticos
[0] Salir                           - Cierra el sistema
```

## 🔄 Flujos de Venta

### ✅ Flujo CLI (Consola) - CON DESCUENTO DE STOCK
1. Usuario selecciona opción `[6]` en menú principal
2. Busca y agrega productos al carrito
3. Confirma transacción
4. Sistema ejecuta:
   - ✅ Inserta venta en tabla `ventas`
   - ✅ Inserta detalles en tabla `detalles_ventas`
   - ✅ **DESCUENTA STOCK** en tabla `productos` ← `transacciones_db.py`

### ⚠️ Flujo GUI (Interfaz Gráfica) - PROBLEMA IDENTIFICADO
1. Usuario hace clic en "CAJA POS (VENTAS)" en menú lateral
2. Busca y agrega productos al carrito visual
3. Hace clic en "PROCESAR COBRO" → calcula vuelto
4. Sistema ejecuta:
   - ✅ Inserta venta en tabla `ventas`
   - ✅ Inserta detalles en tabla `detalles_ventas`
   - ✅ **DESCUENTA STOCK CORRECTAMENTE** `productos` ← `interfaz_gui.py`

**Ubicación del problema:** `pos_gui/interfaz_gui.py` → Función `registrar_transaccion_venta()`
**Solución:** Agregar sentencia `UPDATE` para restar cantidad de `stock_disponible`

## 💡 Estándares de Desarrollo

Este proyecto sigue reglas estrictas de calidad (ver `instrucciones.txt`):

1. ✅ **Lazy Loading Estricto** - Importaciones bajo demanda
2. ✅ **Manejo de Errores** - Try/except en bucles y condicionales
3. ✅ **Estándar MIT** - Código de nivel industrial
4. ✅ **Modularidad Absoluta** - Independencia entre componentes
5. ✅ **Entorno Virtual Mandatorio** - Aislamiento de dependencias
6. ✅ **Formato de Strings** - Usar `.format()` (prohibidos f-strings)
7. ✅ **Limpieza de Consola** - Al inicializar cada módulo
8. ✅ **Aprobación Explícita** - Toda modificación requiere autorización
9. ✅ **Preservación de Nombres** - Mantener compatibilidad de dependencias

## ⚡ Comandos Útiles

Ver `comandos.txt` para lista completa. Ejemplos:
```bash
# Crear entorno virtual
python -m venv .venv

# Ejecutar sistema
python central.py

# Activar entorno (PowerShell)
.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt
```

## 📊 Tablas de Base de Datos

### Tabla: `productos`
- `id` (PK) - Identificador único
- `nombre` - Nombre del producto
- `detalle` - Descripción o categoría
- `precio_adquisicion` - Costo de compra
- `precio_venta` - Precio de venta
- `stock_disponible` - Cantidad en inventario ← Se descuenta en ventas
- `estado` - Activo/Inactivo
- Más campos según esquema en `datos.sql`

### Tabla: `ventas`
- `id` (PK) - ID de transacción
- `creado_en` - Timestamp de la venta
- `total` - Monto total facturado
- Referencia desde `detalles_ventas` (FK)

### Tabla: `detalles_ventas`
- `id` (PK) - ID del renglón
- `venta_id` (FK) - Referencia a `ventas.id`
- `producto_id` (FK) - Referencia a `productos.id`
- `cantidad` - Unidades vendidas
- `precio_unitario` - Precio en el momento de la venta
- `costo_unitario_historico` - Costo para auditoría

## 🐛 Problemas Conocidos y Soluciones

### Descuento de Stock en GUI
**Estado:** 📊 Implementado
**Ubicación:** `pos_gui/interfaz_gui.py` línea ~200
sql_actualizar_stock = (
    "UPDATE productos "
    "SET stock_disponible = stock_disponible - ? "
    "WHERE id = ?"
)
cursor.execute(sql_actualizar_stock, (
    int(item["cantidad"]),
    int(item["producto_id"])
))
```

## 📝 Notas Finales

- El sistema está diseñado para ser **altamente modular y resiliente**
- Cada interfaz (CLI/GUI) es **completamente independiente**
- Los datos persisten en **SQLite** con integridad referencial
- Los reportes se generan en **formato JSON** automáticamente
- Requiere **Python 3.7+** y entorno virtual
- Sistema totalmente credo en un ENTORNO VIRTUAL