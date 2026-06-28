"""
Módulo: pos_cli/transacciones_db.py
Descripción: Capa transaccional aislada para la persistencia de ventas en la CLI.
             Maneja la inserción de cabeceras, detalles de líneas y decremento 
             de stock de forma local sin alterar los scripts maestros de src/.
Licencia: MIT
"""

import os
import sys

def limpiar_consola_sistema():
    """
    Limpia los flujos de la consola de comandos según el sistema operativo.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Regla 7: Ejecución mandatoria de limpieza al inicializar el módulo en memoria
limpiar_consola_sistema()

def insertar_cabecera_venta(db_path, monto_total):
    """
    Asienta un registro global en la tabla de ventas y retorna su ID autoincremental.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Inserción limpia de la cabecera transaccional
        sql = "INSERT INTO ventas (total) VALUES (?);"
        cursor.execute(sql, (monto_total,))
        conexion.commit()
        
        return cursor.lastrowid
    except sqlite3.Error as e:
        print("Error de SQLite al registrar cabecera de venta: {0}".format(e))
        if conexion:
            conexion.rollback()
        return "FALLO_SQL"
    except Exception as e:
        print("Anomalía inesperada en cabecera de venta: {0}".format(e))
        return "FALLO_INTERNO"
    finally:
        if conexion:
            conexion.close()

def insertar_detalle_linea(db_path, venta_id, producto_id, cantidad, precio_unitario, costo_unitario_historico=0.0):
    """
    Graba el desglose detallado por cada artículo acoplado a la transacción,
    almacenando el costo de adquisición histórico para auditorías de ganancias.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Sentencia SQL corregida con la columna exacta de datos.sql
        sql = (
            "INSERT INTO detalles_ventas (venta_id, producto_id, cantidad, precio_unitario, costo_unitario_historico) "
            "VALUES (?, ?, ?, ?, ?);"
        )
        cursor.execute(sql, (venta_id, producto_id, cantidad, precio_unitario, costo_unitario_historico))
        conexion.commit()
        
        return "INSERCION_DETALLE_CONFORME"
    except sqlite3.Error as e:
        print("Error de SQLite al registrar línea de detalle: {0}".format(e))
        if conexion:
            conexion.rollback()
        return "FALLO_SQL"
    except Exception as e:
        print("Anomalía inesperada en renglón de venta: {0}".format(e))
        return "FALLO_INTERNO"
    finally:
        if conexion:
            conexion.close()

def actualizar_stock_decremento(db_path, producto_id, cantidad_a_restar):
    """
    Aplica una reducción física directa al inventario del producto vendido.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Descuento aritmético defensivo en caliente
        sql = "UPDATE productos SET stock_disponible = stock_disponible - ? WHERE id = ?;"
        cursor.execute(sql, (cantidad_a_restar, producto_id))
        conexion.commit()
        
        return "STOCK_DECREMENTADO_CON_EXITO"
    except sqlite3.Error as e:
        print("Error de SQLite al restar existencias del inventario: {0}".format(e))
        if conexion:
            conexion.rollback()
        return "FALLO_SQL"
    except Exception as e:
        print("Anomalía inesperada al actualizar stock: {0}".format(e))
        return "FALLO_INTERNO"
    finally:
        if conexion:
            conexion.close()