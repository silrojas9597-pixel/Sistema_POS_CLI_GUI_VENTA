"""
Módulo: eliminar_tabla.py
Descripción: Proporciona funciones independientes para eliminar productos 
             individuales o destruir la tabla 'productos', con manejo 
             avanzado de restricciones de integridad (Foreign Keys) y 
             visualización avanzada de métricas financieras.
Licencia: MIT
"""

import os

try:
    from colorama import init, Fore, Style, Back
    init(autoreset=True, strip=False)
except ImportError:
    class _FallbackColor:
        def __getattr__(self, name):
            return ""
    Fore = Back = Style = _FallbackColor()


def eliminar_producto(db_path, producto_id):
    """
    Elimina un producto de la tabla 'productos' de manera segura.
    Incluye manejo de excepciones para integridad referencial (no borrar si tiene ventas).
    """
    import sqlite3  # Lazy Loading Estricto
    
    if not isinstance(producto_id, int) or producto_id <= 0:
        print("Error: El ID del producto debe ser un entero positivo.")
        return False

    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;") # Asegurar validación de integridad
        
        # Verificar existencia
        cursor.execute("SELECT id, nombre FROM productos WHERE id = ?;", (producto_id,))
        producto = cursor.fetchone()
        if not producto:
            print(Fore.RED + "Error: No existe ningún producto con el ID {0}.".format(producto_id))
            return False
            
        # Intentar eliminación
        cursor.execute("DELETE FROM productos WHERE id = ?;", (producto_id,))
        conexion.commit()
        
        print(Fore.GREEN + "Éxito: El producto '{0}' (ID: {1}) fue eliminado permanentemente.".format(producto[1], producto_id))
        return True
        
    except sqlite3.IntegrityError:
        # Captura específica para restricciones de Foreign Key
        print(Fore.RED + "Error: No se puede eliminar el producto ID {0}. Tiene registros asociados (ventas) que impiden su borrado por seguridad.".format(producto_id))
        return False
    except sqlite3.Error as e:
        print(Fore.RED + "Error de SQLite al eliminar el producto: {0}".format(e))
        if conexion:
            conexion.rollback()
        return False
    except Exception as e:
        print(Fore.RED + "Error inesperado al eliminar el producto: {0}".format(e))
        if conexion:
            conexion.rollback()
        return False
    finally:
        if conexion:
            conexion.close()


def eliminar_tabla_productos(db_path):
    """
    Elimina por completo la tabla 'productos'.
    Captura errores si existen dependencias activas.
    """
    import sqlite3  # Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        cursor.execute("DROP TABLE IF EXISTS productos;")
        conexion.commit()
        
        print(Fore.GREEN + "Éxito: La tabla 'productos' y todos sus registros fueron destruidos por completo.")
        return True
        
    except sqlite3.IntegrityError:
        print(Fore.RED + "Error: No se puede eliminar la tabla porque existen tablas dependientes que la usan como referencia.")
        return False
    except sqlite3.Error as e:
        print(Fore.RED + "Error de SQLite al destruir la tabla: {0}".format(e))
        if conexion:
            conexion.rollback()
        return False
    except Exception as e:
        print(Fore.RED + "Error inesperado al destruir la tabla: {0}".format(e))
        if conexion:
            conexion.rollback()
        return False
    finally:
        if conexion:
            conexion.close()


def obtener_productos_lazy_local(db_path):
    """
    Cargador perezoso local para listar las existencias con todas sus columnas financieras.
    """
    import sqlite3  # Lazy Loading Estricto
    
    if not os.path.exists(db_path):
        return

    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='productos';")
        if not cursor.fetchone():
            return

        # Se extraen todas las columnas necesarias para calcular beneficio y ROI
        cursor.execute("SELECT id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible FROM productos;")
        while True:
            fila = cursor.fetchone()
            if fila is None:
                break
            yield fila
    except Exception:
        return
    finally:
        if conexion:
            conexion.close()


def _buscar_local_por_nombre(db_path, criterio_nombre):
    """
    Función de apoyo interna para buscar y listar coincidencias por nombre con datos financieros completos.
    """
    import sqlite3  # Lazy Loading Estricto
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        sentencia = "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible FROM productos WHERE LOWER(nombre) LIKE LOWER(?);"
        cursor.execute(sentencia, ('%' + criterio_nombre.strip() + '%',))
        return cursor.fetchall()
    except sqlite3.Error:
        return []
    finally:
        if 'conexion' in locals() and conexion:
            conexion.close()


def mostrar_menu_eliminacion(db_path):
    """
    Menú interactivo CLI con gestión de errores y visualización completa en formato de tabla.
    """
    while True:
        try:
            print(Fore.CYAN + "\n=== MÓDULO DE ELIMINACIÓN Y LIMPIEZA ===")
            print("1. Ver existencias actuales (Vista Completa Financiera)")
            print("2. Eliminar un producto por ID")
            print("3. Buscar Producto por NOMBRE para Eliminar")
            print(Fore.YELLOW + "4. Destruir tabla completa (DROP TABLE)")
            print(Fore.RED + "5. Salir")
            print(Fore.CYAN + "----------------------------------------")
            
            opcion = input("Seleccione una opción (1-5): ").strip()
            
            if opcion == "1":
                print(Fore.CYAN + "\n--- INVENTARIO Y CONTROL DE EXISTENCIAS ---")
                cargador = obtener_productos_lazy_local(db_path)
                encontrados = False
                
                # Formato tabular alineado con anchos estáticos
                formato = "| {:<5} | {:<20} | {:<20} | {:<12} | {:<12} | {:<11} | {:<8} | {:<6} |"
                separador = "+{0}+{1}+{2}+{3}+{4}+{5}+{6}+{7}+".format("-" * 7, "-" * 22, "-" * 22, "-" * 14, "-" * 14, "-" * 13, "-" * 10, "-" * 8)
                
                if cargador:
                    for p in cargador:
                        if not encontrados:
                            # Imprime la cabecera únicamente si se detecta al menos un registro
                            print(separador)
                            print(formato.format("ID", "NOMBRE", "DETALLES", "COSTO ADQ.", "PRECIO VTA.", "BENEFICIO", "ROI", "STOCK"))
                            print(separador)
                            encontrados = True
                        
                        p_id = p[0]
                        p_nombre = p[1]
                        p_detalle = p[2] or "(Vacío)"
                        p_costo = p[3] if p[3] is not None else 0.0
                        p_vta = p[4] if p[4] is not None else 0.0
                        p_stock = p[5] if p[5] is not None else 0
                        
                        # Cálculos en tiempo de ejecución
                        beneficio = p_vta - p_costo
                        roi = (beneficio / p_costo) * 100 if p_costo > 0 else 0.0
                        
                        print(formato.format(
                            str(p_id),
                            str(p_nombre)[:20],
                            str(p_detalle)[:20],
                            "${0:.2f}".format(p_costo),
                            "${0:.2f}".format(p_vta),
                            "${0:.2f}".format(beneficio),
                            "{0:.1f}%".format(roi),
                            str(p_stock)
                        ))
                    
                    if encontrados:
                        print(separador)
                
                if not encontrados:
                    print(Fore.YELLOW + "No hay productos registrados ni tablas activas para mostrar.")
                    
            elif opcion == "2":
                print(Fore.YELLOW + "\n--- Eliminar Producto Individual ---")
                id_input = input("Ingrese el ID del producto a eliminar: ").strip()
                try:
                    producto_id = int(id_input)
                except ValueError:
                    print(Fore.RED + "Error: El ID debe ser un número entero válido.")
                    continue
                
                confirmacion = input("¿Está seguro de eliminar el ID {0}? S/N: ".format(producto_id)).strip().upper()
                if confirmacion == "S":
                    eliminar_producto(db_path, producto_id)
                else:
                    print("Operación cancelada.")

            elif opcion == "3":
                print(Fore.YELLOW + "\n--- Buscar Producto por Nombre para Eliminar ---")
                nombre_input = input("Ingrese el nombre (o parte de él) a buscar: ").strip()
                if not nombre_input:
                    print(Fore.RED + "Error: El criterio de búsqueda no puede estar vacío.")
                    continue
                
                coincidencias = _buscar_local_por_nombre(db_path, nombre_input)
                if not coincidencias:
                    print(Fore.RED + "No se encontraron registros que coincidan con '{0}'.".format(nombre_input))
                    continue
                
                print(Fore.GREEN + "\n--- Coincidencias encontradas ---")
                formato = "| {:<5} | {:<20} | {:<20} | {:<12} | {:<12} | {:<11} | {:<8} | {:<6} |"
                separador = "+{0}+{1}+{2}+{3}+{4}+{5}+{6}+{7}+".format("-" * 7, "-" * 22, "-" * 22, "-" * 14, "-" * 14, "-" * 13, "-" * 10, "-" * 8)
                
                print(separador)
                print(formato.format("ID", "NOMBRE", "DETALLES", "COSTO ADQ.", "PRECIO VTA.", "BENEFICIO", "ROI", "STOCK"))
                print(separador)
                
                for p in coincidencias:
                    p_id = p[0]
                    p_nombre = p[1]
                    p_detalle = p[2] or "(Vacío)"
                    p_costo = p[3] if p[3] is not None else 0.0
                    p_vta = p[4] if p[4] is not None else 0.0
                    p_stock = p[5] if p[5] is not None else 0
                    
                    beneficio = p_vta - p_costo
                    roi = (beneficio / p_costo) * 100 if p_costo > 0 else 0.0
                    
                    print(formato.format(
                        str(p_id),
                        str(p_nombre)[:20],
                        str(p_detalle)[:20],
                        "${0:.2f}".format(p_costo),
                        "${0:.2f}".format(p_vta),
                        "${0:.2f}".format(beneficio),
                        "{0:.1f}%".format(roi),
                        str(p_stock)
                    ))
                print(separador)
                
                id_seleccion = input("Seleccione e Ingrese el ID del producto exacto a eliminar: ").strip()
                try:
                    producto_id = int(id_seleccion)
                except ValueError:
                    print(Fore.RED + "Error: Selección inválida.")
                    continue
                
                id_valido = False
                for prod in coincidencias:
                    if prod[0] == producto_id:
                        id_valido = True
                        break
                        
                if id_valido:
                    confirmacion = input("¿Está seguro de eliminar el ID {0}? S/N: ".format(producto_id)).strip().upper()
                    if confirmacion == "S":
                        eliminar_producto(db_path, producto_id)
                    else:
                        print("Operación cancelada.")
                else:
                    print(Fore.RED + "El ID ingresado no corresponde a ninguna de las coincidencias listadas.")
                    
            elif opcion == "4":
                print(Fore.RED + Back.BLACK + "\n⚠️ ¡ADVERTENCIA CRÍTICA! ⚠️")
                print(Fore.RED + "Esta operación ejecutará un 'DROP TABLE', lo que eliminará la tabla 'productos'")
                print(Fore.RED + "y TODOS sus datos permanentemente.")
                
                confirmacion = input("\n¿Está ABSOLUTAMENTE seguro de borrar la tabla completa? (Escriba 'ELIMINAR' para confirmar): ").strip()
                if confirmacion == "ELIMINAR":
                    eliminar_tabla_productos(db_path)
                else:
                    print("Operación de destrucción de tabla cancelada.")
                    
            elif opcion == "5":
                print("Saliendo del módulo de eliminación...")
                break
            else:
                print(Fore.RED + "Opción no válida. Intente nuevamente.")
                
        except Exception as e:
            print(Fore.RED + "Se ha producido un error inesperado en el menú de eliminación: {0}".format(e))


if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    directorio_raiz = os.path.dirname(directorio_actual)
    ruta_db = os.path.join(directorio_raiz, "datos.db")
    
    mostrar_menu_eliminacion(ruta_db)