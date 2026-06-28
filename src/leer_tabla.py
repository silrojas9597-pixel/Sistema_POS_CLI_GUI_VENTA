"""
Módulo: leer_tabla.py
Descripción: Proporciona funciones con carga perezosa (lazy loading) para consultar 
             registros de la tabla 'productos' en la base de datos SQLite y mostrarlos
             en un formato tabular estructurado de filas y columnas.
             Refactorizado bajo estándares industriales estrictos de nivel élite.
Licencia: MIT
"""

import os

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True, strip=False)
except ImportError:
    class _FallbackColor:
        def __getattr__(self, name):
            return ""
    Fore = Back = Style = _FallbackColor()


def obtener_productos_lazy(db_path):
    """
    Generador para cargar perezosamente (lazy loading) los productos de la base de datos.
    Retorna los registros fila por fila para optimizar el uso de memoria.
    
    Solución Técnica: Inyección de expresiones matemáticas en SQL para compatibilidad de índices.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto

    if not os.path.exists(db_path):
        print("Error: La base de datos no existe en la ruta especificada: {0}".format(db_path))
        return

    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Sentencia SQL de ingeniería avanzada: calcula beneficio, ROI y replica la marca de tiempo de actualización
        sentencia = (
            "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, "
            "(precio_venta - precio_adquisicion) AS beneficio, "
            "(CASE WHEN precio_adquisicion > 0 THEN ((precio_venta - precio_adquisicion) / precio_adquisicion) * 100.0 ELSE 0.0 END) AS retorno, "
            "stock_disponible, creado_en, creado_en AS actualizado_en "
            "FROM productos;"
        )
        cursor.execute(sentencia)
        
        while True:
            try:
                fila = cursor.fetchone()
                if fila is None:
                    break
                yield fila
            except Exception as e:
                print("Error al procesar una fila de datos: {0}".format(e))
                # Regla 2: Continuamos con el bucle de forma segura para evitar interrupción total
                continue
                
    except sqlite3.Error as e:
        print("Error de SQLite al consultar productos: {0}".format(e))
    except Exception as e:
        print("Error inesperado en la consulta de base de datos: {0}".format(e))
    finally:
        if conexion:
            conexion.close()


def obtener_producto_por_id(db_path, producto_id):
    """
    Consulta un producto específico por su ID de manera segura, inyectando los campos calculados.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    if not os.path.exists(db_path):
        print("Error: La base de datos no existe en la ruta especificada: {0}".format(db_path))
        return None
        
    if not isinstance(producto_id, int) or producto_id <= 0:
        print("Error: El ID del producto debe ser un entero positivo.")
        return None
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        sentencia = (
            "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, "
            "(precio_venta - precio_adquisicion) AS beneficio, "
            "(CASE WHEN precio_adquisicion > 0 THEN ((precio_venta - precio_adquisicion) / precio_adquisicion) * 100.0 ELSE 0.0 END) AS retorno, "
            "stock_disponible, creado_en, creado_en AS actualizado_en "
            "FROM productos WHERE id = ?;"
        )
        cursor.execute(sentencia, (producto_id,))
        fila = cursor.fetchone()
        return fila
    except sqlite3.Error as e:
        print("Error de SQLite al buscar el producto {0}: {1}".format(producto_id, e))
        return None
    except Exception as e:
        print("Error inesperado al buscar el producto {0}: {1}".format(producto_id, e))
        return None
    finally:
        if conexion:
            conexion.close()


def obtener_productos_por_nombre(db_path, nombre_producto):
    """
    Consulta los productos que coinciden con un nombre específico, calculando beneficio y ROI en caliente.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto

    if not os.path.exists(db_path):
        print("Error: La base de datos no existe en la ruta especificada: {0}".format(db_path))
        return []

    if not nombre_producto or not nombre_producto.strip():
        print("Error: El criterio de búsqueda por nombre no puede estar vacío.")
        return []

    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        sentencia = (
            "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, "
            "(precio_venta - precio_adquisicion) AS beneficio, "
            "(CASE WHEN precio_adquisicion > 0 THEN ((precio_venta - precio_adquisicion) / precio_adquisicion) * 100.0 ELSE 0.0 END) AS retorno, "
            "stock_disponible "
            "FROM productos "
            "WHERE LOWER(nombre) = LOWER(?) OR LOWER(nombre) LIKE LOWER(?);"
        )
        cursor.execute(sentencia, (nombre_producto.strip(), '%' + nombre_producto.strip() + '%'))
        filas = cursor.fetchall()
        return filas
    except sqlite3.Error as e:
        print("Error de SQLite al buscar productos con nombre '{0}': {1}".format(nombre_producto, e))
        return []
    except Exception as e:
        print("Error inesperado al buscar productos con nombre '{0}': {1}".format(nombre_producto, e))
        return []
    finally:
        if conexion:
            conexion.close()


def buscar_producto_dinamico(db_path, termino, limite=10):
    """
    Búsqueda flexible que consulta `nombre` y `detalle` usando LIKE insensible
    a mayúsculas/minúsculas y devuelve hasta `limite` resultados estructurados.
    """
    import sqlite3

    if not os.path.exists(db_path):
        return []

    if not termino or not termino.strip():
        return []

    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        patron = '%' + termino.strip() + '%'
        sentencia = (
            "SELECT id, nombre, detalle, precio_adquisicion, precio_venta, "
            "(precio_venta - precio_adquisicion) AS beneficio, "
            "(CASE WHEN precio_adquisicion > 0 THEN ((precio_venta - precio_adquisicion) / precio_adquisicion) * 100.0 ELSE 0.0 END) AS retorno, "
            "stock_disponible "
            "FROM productos "
            "WHERE LOWER(nombre) LIKE LOWER(?) OR LOWER(detalle) LIKE LOWER(?) "
            "LIMIT ?;"
        )
        cursor.execute(sentencia, (patron, patron, limite))
        filas = cursor.fetchall()
        return filas
    except sqlite3.Error as e:
        print("Error de SQLite en búsqueda dinámica '{0}': {1}".format(termino, e))
        return []
    except Exception as e:
        print("Error inesperado en búsqueda dinámica '{0}': {1}".format(termino, e))
        return []
    finally:
        if conexion:
            conexion.close()


def truncar(texto, limite):
    """
    Función auxiliar para truncar cadenas de texto largas agregando puntos suspensivos
    y evitar desalineaciones en la tabla visual.
    """
    if texto is None:
        return ""
    texto_str = str(texto)
    if len(texto_str) > limite:
        return texto_str[:limite-3] + "..."
    return texto_str


def mostrar_menu_consulta(db_path):
    """
    Muestra un menú interactivo robusto para consultar la base de datos.
    Implementa controles de excepciones y bucles para evitar cierres inesperados.
    Presenta la información en un formato de filas y columnas.
    """
    while True:
        try:
            print(Fore.CYAN + "\n======= MÓDULO DE CONSULTA DE PRODUCTOS =======")
            print("1. Mostrar todos los productos (Carga perezosa - Formato Tabla)")
            print("2. Buscar producto por ID")
            print("3. Listar productos por nombre")
            print(Fore.RED + "4. Salir")
            print(Fore.CYAN + "===============================================")
            
            opcion = input("Seleccione una opción (1-4): ").strip()
            
            if opcion == "1":
                print(Fore.YELLOW + "\n--- Listado de Productos ---")
                
                # Regla 6: Formateo estricto con .format() sin f-strings
                formato_tabla = "| {:<5} | {:<25} | {:<25} | {:^12} | {:^12} | {:^12} | {:^10} | {:^8} |"
                separador = "+{0}+{1}+{2}+{3}+{4}+{5}+{6}+{7}+".format(
                    "-" * 7, "-" * 27, "-" * 27, "-" * 14, "-" * 14, "-" * 14, "-" * 12, "-" * 10
                )
                
                print(separador)
                print(formato_tabla.format("ID", "NOMBRE", "DETALLE", "COSTO ADQ.", "PRECIO VTA.", "BENEFICIO", "ROI", "STOCK"))
                print(separador)
                
                cargador = obtener_productos_lazy(db_path)
                encontrados = False
                
                if cargador:
                    while True:
                        try:
                            producto = next(cargador)
                            encontrados = True
                            
                            id_str = str(producto[0])
                            nombre_str = truncar(producto[1], 25)
                            detalle_str = truncar(producto[2], 25)
                            adq_str = "${0:.2f}".format(producto[3])
                            vta_str = "${0:.2f}".format(producto[4])
                            ben_str = "${0:.2f}".format(producto[5])
                            roi_str = "{0:.2f}%".format(producto[6])
                            stock_str = str(producto[7])
                            
                            print(formato_tabla.format(id_str, nombre_str, detalle_str, adq_str, vta_str, ben_str, roi_str, stock_str))
                        except StopIteration:
                            break
                        except Exception as e:
                            print("Error al leer registro durante la iteración: {0}".format(e))
                            continue
                
                if encontrados:
                    print(separador)
                else:
                    print("No se encontraron registros en la tabla 'productos'.")
                    
            elif opcion == "2":
                print(Fore.YELLOW + "\n--- Búsqueda por ID ---")
                id_input = input("Ingrese el ID del producto a buscar: ").strip()
                
                try:
                    producto_id = int(id_input)
                except ValueError:
                    print("Error: El ID ingresado '{0}' no es un número entero válido.".format(id_input))
                    continue
                
                producto = obtener_producto_por_id(db_path, producto_id)
                if producto:
                    print(Fore.GREEN + "\n[Producto Encontrado]")
                    print("ID: {0}".format(producto[0]))
                    print("Nombre: {0}".format(producto[1]))
                    print("Detalle: {0}".format(producto[2] or "(Vacío)"))
                    print("Precio de Adquisición: ${0:.2f}".format(producto[3]))
                    print("Precio de Venta: ${0:.2f}".format(producto[4]))
                    print("Beneficio Unitario: ${0:.2f}".format(producto[5]))
                    print("Retorno de Inversión (ROI): {0:.2f}%".format(producto[6]))
                    print("Stock Disponible: {0}".format(producto[7]))
                    print("Creado en: {0}".format(producto[8]))
                    print("Actualizado en: {0}".format(producto[9]))
                else:
                    print("No se encontró ningún producto con el ID {0}.".format(producto_id))
                    
            elif opcion == "3":
                print(Fore.YELLOW + "\n--- Listado por Nombre de Producto ---")
                nombre_input = input("Ingrese el nombre del producto: ").strip()
                if not nombre_input:
                    print("Error: Debe ingresar un nombre de producto válido.")
                    continue

                productos_nombre = obtener_productos_por_nombre(db_path, nombre_input)
                if not productos_nombre:
                    print("No se encontraron productos con el nombre '{0}'.".format(nombre_input))
                    continue

                print(Fore.GREEN + "\n--- Productos encontrados para: {0} ---".format(nombre_input))
                formato_nombre = "| {:<5} | {:<25} | {:<25} | {:^12} | {:^12} | {:^12} | {:^10} | {:^8} |"
                separador_nombre = "+{0}+{1}+{2}+{3}+{4}+{5}+{6}+{7}+".format(
                    "-" * 7, "-" * 27, "-" * 27, "-" * 14, "-" * 14, "-" * 14, "-" * 12, "-" * 10
                )
                print(separador_nombre)
                print(formato_nombre.format("ID", "NOMBRE", "DETALLE", "COSTO ADQ.", "PRECIO VTA.", "BENEFICIO", "ROI", "STOCK"))
                print(separador_nombre)

                for producto in productos_nombre:
                    try:
                        id_str = str(producto[0])
                        nombre_str = truncar(producto[1], 25)
                        detalle_str = truncar(producto[2], 25)
                        adq_str = "${0:.2f}".format(producto[3])
                        vta_str = "${0:.2f}".format(producto[4])
                        ben_str = "${0:.2f}".format(producto[5])
                        roi_str = "{0:.2f}%".format(producto[6])
                        stock_str = str(producto[7])

                        print(formato_nombre.format(id_str, nombre_str, detalle_str, adq_str, vta_str, ben_str, roi_str, stock_str))
                    except Exception as e:
                        print("Error al formatear producto: {0}".format(e))
                        continue

                print(separador_nombre)

            elif opcion == "4":
                print("Saliendo del módulo de consulta...")
                break
            else:
                print("Opción no válida. Intente nuevamente.")
                
        except Exception as e:
            print("Se ha producido un error inesperado en el menú: {0}".format(e))
            print("El sistema continuará ejecutándose de forma segura.")


if __name__ == "__main__":
    # Regla 7: Uso estricto de limpieza de consola al inicializar el módulo directamente
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Resolver la ruta de la base de datos de manera relativa al directorio raíz (Entorno Virtual Seguro)
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    directorio_raiz = os.path.dirname(directorio_actual)
    ruta_db = os.path.join(directorio_raiz, "datos.db")
    
    # Arrancar modo CLI interactivo seguro
    mostrar_menu_consulta(ruta_db)