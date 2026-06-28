"""
Módulo: editar_tabla.py
Descripción: Proporciona funciones independientes para buscar y actualizar registros 
             en la tabla 'productos' de la base de datos SQLite, garantizando 
             carga perezosa (lazy loading), independencia modular y resiliencia.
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


def actualizar_producto(db_path, producto_id, nombre=None, detalle=None, precio_adquisicion=None, precio_venta=None, stock_disponible=None, categoria_id=None):
    """
    Actualiza de forma selectiva las columnas de un producto existente en la base de datos.
    Solo se modifican los campos cuyo valor no sea None.
    """
    import sqlite3  # Lazy Loading Estricto
    
    if not isinstance(producto_id, int) or producto_id <= 0:
        print("Error: El ID del producto debe ser un entero positivo.")
        return False
        
    if not os.path.exists(db_path):
        print("Error: La base de datos no existe en la ruta especificada: {0}".format(db_path))
        return False
        
    asignaciones = []
    valores = []
    
    if nombre is not None:
        asignaciones.append("nombre = ?")
        valores.append(nombre)
    if detalle is not None:
        asignaciones.append("detalle = ?")
        valores.append(detalle)
    if precio_adquisicion is not None:
        asignaciones.append("precio_adquisicion = ?")
        valores.append(precio_adquisicion)
    if precio_venta is not None:
        asignaciones.append("precio_venta = ?")
        valores.append(precio_venta)
    if stock_disponible is not None:
        asignaciones.append("stock_disponible = ?")
        valores.append(stock_disponible)
    if categoria_id is not None:
        asignaciones.append("categoria_id = ?")
        valores.append(categoria_id)
        
    if not asignaciones:
        print("Aviso: No se proporcionaron campos para actualizar en el producto ID {0}.".format(producto_id))
        return False
        
    valores.append(producto_id)
    sentencia_sql = "UPDATE productos SET {0} WHERE id = ?;".format(", ".join(asignaciones))
    
    conexion = None
    exito = False
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        cursor.execute(sentencia_sql, tuple(valores))
        
        if cursor.rowcount > 0:
            conexion.commit()
            print(Fore.GREEN + "Éxito: Producto ID {0} actualizado correctamente en la base de datos.".format(producto_id))
            exito = True
        else:
            print(Fore.YELLOW + "Aviso: No se encontró ningún producto con el ID {0}. Ningún dato fue modificado.".format(producto_id))
            
    except sqlite3.Error as e:
        if conexion:
            conexion.rollback()
        print(Fore.RED + "Error de SQLite al actualizar el producto ID {0}: {1}".format(producto_id, e))
    except Exception as e:
        if conexion:
            conexion.rollback()
        print(Fore.RED + "Error inesperado en el módulo de edición para el ID {0}: {1}".format(producto_id, e))
    finally:
        if conexion:
            conexion.close()
            
    return exito


def _listar_todos_productos(db_path):
    """
    Función interna para listar todos los productos registrados con la columna Detalles.
    """
    import sqlite3
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre, detalle, precio_venta, stock_disponible, categoria_id FROM productos;")
        productos = cursor.fetchall()
        
        if not productos:
            print(Fore.YELLOW + "No hay productos registrados en la base de datos.")
            return

        print(Fore.CYAN + "\n--- LISTADO COMPLETO DE PRODUCTOS ---")
        formato = "| {:<5} | {:<25} | {:<25} | {:<15} | {:<10} | {:<5} |"
        separador = "+{0}+{1}+{2}+{3}+{4}+{5}+".format("-" * 7, "-" * 27, "-" * 27, "-" * 17, "-" * 12, "-" * 7)
        
        print(separador)
        print(formato.format("ID", "NOMBRE", "DETALLES", "PRECIO VTA.", "STOCK", "CAT_ID"))
        print(separador)
        
        for prod in productos:
            detalle_texto = str(prod[2] or "(Vacío)")
            print(formato.format(
                str(prod[0]), 
                str(prod[1])[:25], 
                detalle_texto[:25], 
                "${0:.2f}".format(prod[3]), 
                str(prod[4]), 
                str(prod[5])
            ))
        print(separador)
        
    except sqlite3.Error as e:
        print(Fore.RED + "Error al consultar la base de datos: {0}".format(e))
    finally:
        if 'conexion' in locals() and conexion:
            conexion.close()


def _listar_stock_completo(db_path):
    """
    Función para listar el stock incorporando la columna Detalles para mayor claridad.
    """
    import sqlite3
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre, detalle, stock_disponible FROM productos;")
        stock_data = cursor.fetchall()
        
        if not stock_data:
            print(Fore.YELLOW + "No hay registros de stock disponibles.")
            return
            
        print(Fore.MAGENTA + "\n--- INVENTARIO DE STOCK ACTUAL ---")
        formato = "| {:<5} | {:<25} | {:<25} | {:<10} |"
        separador = "+{0}+{1}+{2}+{3}+".format("-" * 7, "-" * 27, "-" * 27, "-" * 12)
        
        print(separador)
        print(formato.format("ID", "NOMBRE", "DETALLES", "STOCK"))
        print(separador)
        
        for item in stock_data:
            detalle_texto = str(item[2] or "(Vacío)")
            print(formato.format(
                str(item[0]), 
                str(item[1])[:25], 
                detalle_texto[:25], 
                str(item[3])
            ))
        print(separador)
        
    except sqlite3.Error as e:
        print(Fore.RED + "Error al consultar el stock: {0}".format(e))
    finally:
        if 'conexion' in locals() and conexion:
            conexion.close()


def _buscar_local_por_id(db_path, producto_id):
    """
    Función de apoyo interna para recuperar un registro por ID.
    """
    import sqlite3
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        sentencia = "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible, categoria_id FROM productos WHERE id = ?;"
        cursor.execute(sentencia, (producto_id,))
        return cursor.fetchone()
    except sqlite3.Error:
        return None
    finally:
        if 'conexion' in locals() and conexion:
            conexion.close()


def _buscar_local_por_nombre(db_path, criterio_nombre):
    """
    Función de apoyo interna para listar coincidencias por nombre.
    """
    import sqlite3
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        sentencia = "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible, categoria_id FROM productos WHERE LOWER(nombre) LIKE LOWER(?);"
        cursor.execute(sentencia, ('%' + criterio_nombre.strip() + '%',))
        return cursor.fetchall()
    except sqlite3.Error:
        return []
    finally:
        if 'conexion' in locals() and conexion:
            conexion.close()


def _ejecutar_formulario_edicion(db_path, producto_datos):
    """
    Maneja el flujo de captura de datos en consola para un producto.
    """
    try:
        p_id, p_nombre, p_detalle, p_adq, p_vta, p_stock, p_cat = producto_datos
        
        print(Fore.CYAN + "\n--- EDITANDO PRODUCTO REGISTRADO ---")
        print("ID Actual: {0}".format(p_id))
        print("1. Nombre actual: {0}".format(p_nombre))
        print("2. Detalle actual: {0}".format(p_detalle or "(Vacío)"))
        print("3. Costo Adquisición actual: ${0:.2f}".format(p_adq))
        print("4. Precio Venta actual: ${0:.2f}".format(p_vta))
        print("5. Stock actual: {0}".format(p_stock))
        print("6. ID Categoría actual: {0}".format(p_cat))
        print(Fore.CYAN + "--------------------------------------------------")
        print("Presione ENTER (deje vacío) en cualquier campo para MANTENER su valor actual.\n")

        nuevo_nombre = input("Nuevo Nombre: ").strip() or None
        nuevo_detalle = input("Nuevo Detalle/Descripción: ").strip() or None
        
        def _parse_input_float(msg):
            val = input(msg).strip()
            if not val: return None
            try: return float(val)
            except: return -1.0

        def _parse_input_int(msg):
            val = input(msg).strip()
            if not val: return None
            try: return int(val)
            except: return -1

        n_adq = _parse_input_float("Nuevo Precio de Adquisición: ")
        n_vta = _parse_input_float("Nuevo Precio de Venta: ")
        n_stock = _parse_input_int("Nuevo Stock Disponible: ")
        n_cat = _parse_input_int("Nueva ID de Categoría Relacionada: ")

        actualizar_producto(
            db_path=db_path,
            producto_id=p_id,
            nombre=nuevo_nombre,
            detalle=nuevo_detalle,
            precio_adquisicion=n_adq if (n_adq is not None and n_adq >= 0) else None,
            precio_venta=n_vta if (n_vta is not None and n_vta >= 0) else None,
            stock_disponible=n_stock if (n_stock is not None and n_stock >= 0) else None,
            categoria_id=n_cat if (n_cat is not None and n_cat >= 0) else None
        )
    except Exception as e:
        print(Fore.RED + "Error al procesar el formulario de captura: {0}".format(e))


def mostrar_menu_edicion(db_path):
    """
    Menú interactivo CLI. Permite ubicar registros mediante ID o Nombre.
    """
    while True:
        try:
            print(Fore.YELLOW + "\n======= MÓDULO DE EDICIÓN DE PRODUCTOS =======")
            print("1. Listar todos los productos")
            print("2. Listar todo el Stock")
            print("3. Buscar Producto por ID para Editar")
            print("4. Buscar Producto por NOMBRE para Editar")
            print(Fore.RED + "5. Volver al Menú Central / Salir")
            print(Fore.YELLOW + "==============================================")
            
            opcion = input("Seleccione una opción (1-5): ").strip()
            
            if opcion == "1":
                _listar_todos_productos(db_path)
                
            elif opcion == "2":
                _listar_stock_completo(db_path)
                
            elif opcion == "3":
                id_input = input("\nIngrese el ID del producto que desea modificar: ").strip()
                try:
                    producto_id = int(id_input)
                except ValueError:
                    print(Fore.RED + "Error: El ID ingresado '{0}' no es un número entero válido.".format(id_input))
                    continue
                
                producto = _buscar_local_por_id(db_path, producto_id)
                if producto:
                    _ejecutar_formulario_edicion(db_path, producto)
                else:
                    print(Fore.RED + "No se encontró ningún producto con el ID {0}.".format(producto_id))
                    
            elif opcion == "4":
                nombre_input = input("\nIngrese el nombre (o parte de él) a buscar para editar: ").strip()
                if not nombre_input:
                    print(Fore.RED + "Error: El criterio de búsqueda no puede estar vacío.")
                    continue
                
                # Se eliminó la línea redundante con error y el operador morsa
                coincidencias = _buscar_local_por_nombre(db_path, nombre_input)
                if not coincidencias:
                    print(Fore.RED + "No se encontraron registros que coincidan con '{0}'.".format(nombre_input))
                    continue
                
                print(Fore.GREEN + "\n--- Coincidencias encontradas ---")
                formato_lista = "| {:<5} | {:<25} | {:<25} | {:<12} | {:<8} |"
                separador = "+{0}+{1}+{2}+{3}+{4}+".format("-" * 7, "-" * 27, "-" * 27, "-" * 14, "-" * 10)
                
                print(separador)
                print(formato_lista.format("ID", "NOMBRE", "DETALLES", "PRECIO VTA.", "STOCK"))
                print(separador)
                for prod in coincidencias:
                    detalle_texto = str(prod[2] or "(Vacío)")
                    print(formato_lista.format(
                        str(prod[0]), 
                        str(prod[1])[:25], 
                        detalle_texto[:25], 
                        "${0:.2f}".format(prod[4]), 
                        str(prod[5])
                    ))
                print(separador)
                
                id_seleccion = input("Seleccione e Ingrese el ID del producto exacto a editar: ").strip()
                try:
                    producto_id = int(id_seleccion)
                except ValueError:
                    print(Fore.RED + "Error: Selección inválida.")
                    continue
                
                producto_seleccionado = None
                for prod in coincidencias:
                    if prod[0] == producto_id:
                        producto_seleccionado = prod
                        break
                
                if producto_seleccionado:
                    _ejecutar_formulario_edicion(db_path, producto_seleccionado)
                else:
                    print(Fore.RED + "El ID ingresado no corresponde a ninguna de las coincidencias listadas.")
                    
            elif opcion == "5":
                print("Finalizando sesión y liberando recursos del módulo de edición...")
                break
            else:
                print(Fore.RED + "Opción no válida. Por favor, intente nuevamente dentro del rango permitido.")
                
        except Exception as e:
            print(Fore.RED + "Se ha producido un error crítico inesperado en el menú de edición: {0}".format(e))
            print("Restableciendo el entorno seguro del módulo...")


if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    directorio_raiz = os.path.dirname(directorio_actual)
    ruta_db = os.path.join(directorio_raiz, "datos.db")
    
    mostrar_menu_edicion(ruta_db)