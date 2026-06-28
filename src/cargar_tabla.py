"""
Módulo: cargar_tabla.py
Descripción: Proporciona funciones para insertar registros individuales y en lote 
             en la tabla 'productos' de la base de datos SQLite.
             Refactorizado bajo estándares industriales estrictos de independencia.
Licencia: MIT
"""
from colorama import init, Fore, Style, Back
init(autoreset=True, strip=False)

def registrar_producto(db_path, nombre, detalle=None, precio_adquisicion=0.0, precio_venta=0.0, stock_disponible=0):
    import sqlite3  # Regla 1: Lazy Loading Estricto por función
    
    if not nombre or not nombre.strip():
        print("Error: El nombre del producto no puede estar vacío.")
        return None
        
    conexion = None
    id_producto = None
    try:
        # El parámetro timeout ayuda a mitigar bloqueos temporales si otro módulo lee en paralelo
        conexion = sqlite3.connect(db_path, timeout=5.0)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Inserción preventiva de la categoría por defecto para evitar violaciones de clave foránea
        cursor.execute(
            "INSERT OR IGNORE INTO categorias (id, nombre, descripcion) VALUES (?, ?, ?);",
            (1, "General", "Categoría por defecto del sistema")
        )
        
        # Sentencia SQL corregida y mapeada exactamente con los nombres de la estructura real
        sentencia = (
            "INSERT INTO productos (categoria_id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible) "
            "VALUES (?, ?, ?, ?, ?, ?)"
        )
        
        cursor.execute(sentencia, (
            1,  # ID de la categoría por defecto
            nombre.strip(),
            detalle.strip() if detalle else None,
            float(precio_adquisicion),
            float(precio_venta),
            int(stock_disponible)
        ))
        
        conexion.commit()
        id_producto = cursor.lastrowid
        print("Éxito: Producto registrado individualmente. ID asignado: {0}".format(id_producto))  # Regla 6: .format()
        
    except sqlite3.OperationalError as error:
        print("Error operativo de SQLite al registrar el producto: {0}".format(error))  # Regla 6: .format()
        if conexion:
            conexion.rollback()
    except sqlite3.IntegrityError as error:
        print("Error de integridad al registrar el producto: {0}".format(error))  # Regla 6: .format()
        if conexion:
            conexion.rollback()
    except Exception as error:
        print("Error inesperado en la inserción: {0}".format(error))  # Regla 6: .format()
        if conexion:
            conexion.rollback()
    finally:
        if conexion:
            conexion.close()
            
    return id_producto


def registrar_productos_lote(db_path, lista_productos):
    import sqlite3  # Regla 1: Lazy Loading Estricto por función
    
    if not lista_productos:
        print("Error: La lista de productos provista se encuentra vacía.")
        return None
        
    conexion = None
    try:
        conexion = sqlite3.connect(db_path, timeout=5.0)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        cursor.execute(
            "INSERT OR IGNORE INTO categorias (id, nombre, descripcion) VALUES (?, ?, ?);",
            (1, "General", "Categoría por defecto del sistema")
        )
        
        # Reestructuración del mapeo: El orden ahora coincide estrictamente con la sentencia SQL
        lote_mapeado = []
        for producto in lista_productos:
            lote_mapeado.append((
                1,                    # categoria_id
                producto[0],          # nombre
                producto[1],          # detalle
                float(producto[2]),   # precio_adquisicion
                float(producto[3]),   # precio_venta
                int(producto[4])      # stock_disponible
            ))
            
        sql = """
        INSERT INTO productos (categoria_id, nombre, detalle, precio_adquisicion, precio_venta, stock_disponible)
        VALUES (?, ?, ?, ?, ?, ?);
        """
        
        cursor.executemany(sql, lote_mapeado)
        conexion.commit()
        
        print("Éxito: Lote de {0} productos registrado correctamente en la base de datos.".format(len(lista_productos)))  # Regla 6
        
    except sqlite3.Error as error:
        print("Error de SQLite al registrar el lote de productos: {0}".format(error))  # Regla 6
        if conexion:
            conexion.rollback()
    except Exception as error:
        print("Error inesperado en el subsistema de carga por lote: {0}".format(error))  # Regla 6
        if conexion:
            conexion.rollback()
    finally:
        if conexion:
            conexion.close()


def mostrar_menu(db_path=None):  # Regla 9: Se mantiene nombre original. Se añade firma flexible.
    import os
    from colorama import init
    
    init(autoreset=True, strip=False)
    # Regla 7: Limpieza estricta de consola al inicializar el módulo inmediatamente
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Análisis defensivo de ruta: Si es nulo (ejecución directa), calcula su propia ruta hacia la raíz
    if db_path is None:
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_raiz = os.path.dirname(directorio_actual)
        db_path = os.path.join(directorio_raiz, "datos.db")
    
    while True:
        try:  # Regla 2: Estándar de defensa contra errores para evitar colapsos
            print(" ")
            print(Fore.CYAN + "--- INYECTOR DE REGISTROS - CONTROL DE INVENTARIO ---")
            print("1. Registrar Producto Individual")
            print("2. Cargar Lote de Productos de Prueba (Automático)")
            print(Fore.CYAN + "-----------------------------------------------------")
            print(Fore.RED + "3. Salir")
            print(Fore.CYAN + "-----------------------------------------------------")
            opcion = input("Seleccione una opción (1-3): ").strip()
            
            if opcion == "1":
                print("\n--- Formulario de Entrada Manual ---")
                nombre = input("Nombre del producto (Obligatorio): ")
                detalle = input("Detalle o Presentación (Opcional): ")
                
                try:
                    p_costo = float(input("Precio de adquisición (Ej. 15000): ") or 0.0)
                    p_venta = float(input("Precio de venta al público (Ej. 30000): ") or 0.0)
                    stock = int(input("Stock físico disponible (Ej. 50): ") or 0)
                except ValueError:
                    print("Error: Los precios y el stock deben ser estrictamente numéricos.")
                    continue
                    
                registrar_producto(db_path, nombre, detalle, p_costo, p_venta, stock)
                
            elif opcion == "2":
                print("\nIniciando inserción atómica de registros de prueba...")
                productos_prueba = [
                    ("Mouse Gamer USB", "Mouse óptico con luces RGB y 6 botones configurables.", 15000.0, 30000.0, 50),
                    ("Teclado Mecánico", "Teclado con interruptores táctiles y distribución en español.", 45000.0, 85000.0, 20),
                    ("Monitor 24' IPS", "Resolución Full HD, tasa de refresco de 75Hz.", 750000.0, 1200000.0, 15),
                    ("Memoria RAM 16GB", "DDR4 3200MHz para computadora de escritorio.", 250000.0, 400000.0, 30),
                    ("Disco SSD 1TB", "Unidad de estado sólido NVMe PCIe Gen3.", 350000.0, 550000.0, 25)
                ]
                registrar_productos_lote(db_path, productos_prueba)
                
            elif opcion == "3":
                print("Finalizando sesión del módulo de carga...")
                break
            else:
                print("Opción inválida. Intente de nuevo.")
        except Exception as err_general:
            print("Se ha producido un error inesperado en el menú: {0}".format(err_general))  # Regla 6: .format()


if __name__ == "__main__":
    # Si se ejecuta directamente, se invoca sin argumentos y asume su base de datos local
    mostrar_menu()