"""
Módulo: crear_tabla.py
Descripción: Inicializa la base de datos SQLite ejecutando el script SQL.
             Refactorizado para desacoplamiento total de la interfaz (GUI/CLI).
Licencia: MIT
"""
from colorama import init, Style, Back, Fore

init(autoreset=True, strip=False)

def crear_tablas(db_path, sql_path):
    """
    Lee el archivo SQL especificado y ejecuta su contenido para crear la estructura
    de tablas en la base de datos SQLite.
    
    Refactorización Senior: Se elimina el bloqueo por 'input()' dentro de la función core 
    para permitir que sea invocada de forma transparente por la GUI o controladores externos.
    
    :param db_path: Ruta al archivo de base de datos (.db)
    :param sql_path: Ruta al script de inicialización (.sql)
    :return: True si se ejecutó con éxito, False de lo contrario
    """
    import os
    import sqlite3
    
    if not os.path.exists(sql_path):
        print("Error: El archivo SQL en la ruta '{0}' no existe.".format(sql_path))
        return False
        
    conexion = None
    try:
        # Abrir o crear la base de datos
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Leer el contenido del script SQL
        with open(sql_path, 'r', encoding='utf-8') as archivo_sql:
            sql_contenido = archivo_sql.read()
            
        # Ejecutar el script SQL
        cursor.executescript(sql_contenido)
        conexion.commit()
        
        print("Éxito: Estructura de base de datos creada/verificada en '{0}' usando '{1}'.".format(db_path, sql_path))
        return True
        
    except sqlite3.Error as e:
        print("Error de SQLite al inicializar las tablas: {0}".format(e))
        return False
    except Exception as e:
        print("Error inesperado al inicializar las tablas: {0}".format(e))
        return False
    finally:
        if conexion:
            conexion.close()

if __name__ == "__main__":
    import os
    
    # Si se ejecuta directamente (CLI), resolver las rutas relativas al directorio principal
    directorio_actual = os.path.dirname(os.path.abspath(__file__))
    directorio_raiz = os.path.dirname(directorio_actual)
    
    ruta_db = os.path.join(directorio_raiz, "datos.db")
    ruta_sql = os.path.join(directorio_raiz, "datos.sql")
    
    print(Fore.CYAN + "Iniciando la creación de tablas de forma directa...")
    
    # El flujo de interacción humana se maneja en el punto de entrada, no en el Core
    if crear_tablas(ruta_db, ruta_sql):
        input("Presiona ENTER para seguir: ")