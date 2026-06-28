"""
Módulo: central.py
Descripción: Orquestador maestro del Sistema de Punto de Venta (POS) Modular.
             Coordina, gestiona e invoca los submódulos de persistencia en src/
             y los módulos de terminal comercial dentro de pos_cli/.
             Garantiza la resiliencia del sistema mediante programación defensiva,
             lazy loading estricto e inmunidad ante colapsos por excepciones.
Licencia: MIT
"""

import os
import sys
from colorama import init, Fore, Back, Style

# Regla 1 y 8: SE ELIMINÓ LA IMPORTACIÓN TOP-LEVEL DE "cargar_tabla" PARA EVITAR EL COLAPSO Y AJUSTAR LA CARGA PEREZOSA.

# Inicialización segura de colorama para soporte multiplataforma de colores
init(autoreset=True, strip=False)

def limpiar_pantalla():
    """
    Detecta el sistema operativo subyacente y limpia la consola de comandos.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Asegurar de forma robusta que el directorio raíz se encuentre en el path de búsqueda
directorio_raiz = os.path.dirname(os.path.abspath(__file__))
if directorio_raiz not in sys.path:
    sys.path.insert(0, directorio_raiz)

# Definición inmutable de rutas globales hacia los recursos de datos
RUTA_DB = os.path.join(directorio_raiz, "datos.db")
RUTA_SQL = os.path.join(directorio_raiz, "datos.sql")

def inicializar_base_de_datos():
    """
    Invoca el submódulo de creación de tablas de forma aislada y defensiva.
    """
    try:
        print("\n--- Inicialización de Base de Datos ---")
        from src.crear_tabla import crear_tablas  # Regla 1: Lazy Loading Estricto
        
        exito = crear_tablas(RUTA_DB, RUTA_SQL)
        if exito:
            print(Fore.GREEN + "Éxito: Base de datos verificada e inicializada correctamente.")
        else:
            print(Fore.RED + "Error: La inicialización de la base de datos no pudo completarse.")
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo localizar el módulo 'crear_tabla'. Detalle: {0}".format(e))  # Regla 6: .format()
    except Exception as e:
        print(Fore.RED + "Error anómalo al inicializar el repositorio de datos: {0}".format(e))  # Regla 6: .format()
    finally:
        # Pausa defensiva para permitir la lectura de estados antes del refresco visual
        input("\nPresione Enter para regresar al menú principal...")

def ejecutar_modulo_carga():
    """
    Invoca la interfaz de consola del módulo para el registro de productos.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: El archivo de almacenamiento '{0}' no existe.".format(os.path.basename(RUTA_DB)))  # Regla 6: .format()
            print("Debe inicializar la base de datos (Opción 1) antes de proceder con cargas.")
            input("\nPresione Enter para continuar...")
            return

        from src.cargar_tabla import mostrar_menu  # Regla 1: Lazy Loading Estricto y seguro hacia el paquete src
        mostrar_menu(RUTA_DB)  # Inyección de dependencias limpia cumpliendo la firma del módulo
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo importar 'cargar_tabla'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Error inesperado en el segmento de carga: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_consulta():
    """
    Coordina el módulo interactivo de lectura y búsquedas optimizadas.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: No se detecta una base de datos activa.")
            print("Ejecute la inicialización del sistema (Opción 1) previo a las consultas.")
            input("\nPresione Enter para continuar...")
            return

        from src.leer_tabla import mostrar_menu_consulta  # Regla 1: Lazy Loading Estricto
        mostrar_menu_consulta(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo importar 'leer_tabla'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Error inesperado en el segmento de consultas: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_edicion():
    """
    Establece la conexión con el módulo de modificaciones parciales dinámicas.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: Repositorio de datos ausente.")
            print("Cree las estructuras base (Opción 1) antes de editar registros.")
            input("\nPresione Enter para continuar...")
            return

        from src.editar_tabla import mostrar_menu_edicion  # Regla 1: Lazy Loading Estricto
        mostrar_menu_edicion(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo importar 'editar_tabla'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Error inesperado en el segmento de edición: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_eliminacion():
    """
    Enlaza de manera segura el componente de bajas lógicas/físicas y purga de tablas.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: Base de datos no encontrada.")
            print("Operación abortada. Inicialice el sistema mediante la Opción 1.")
            input("\nPresione Enter para continuar...")
            return

        from src.eliminar_tabla import mostrar_menu_eliminacion  # Regla 1: Lazy Loading Estricto
        mostrar_menu_eliminacion(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo importar 'eliminar_tabla'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Error inesperado en el segmento de eliminación: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_ventas_cli():
    """
    Acopla y ejecuta perezosamente la terminal interactiva de ventas del operador.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: Base de datos no encontrada.")
            print("Inicialice el sistema e introduzca productos antes de abrir el POS.")
            input("\nPresione Enter para continuar...")
            return

        # Regla 1: Lazy Loading Estricto hacia la carpeta independiente pos_cli
        from pos_cli.menu_ventas import ejecutar_bucle_ventas
        ejecutar_bucle_ventas(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo enlazar el entorno 'pos_cli.menu_ventas'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Anomalía interceptada al ejecutar la terminal de ventas: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_historial_ventas():
    """
    Acopla y arranca de manera aislada el panel de auditoría financiera de transacciones.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: Repositorio de datos ausente.")
            print("No existen registros comerciales ni balances que auditar.")
            input("\nPresione Enter para continuar...")
            return

        # Regla 1: Lazy Loading Estricto hacia la carpeta independiente pos_cli
        from pos_cli.historial_ventas import mostrar_historial_interactivo
        mostrar_historial_interactivo(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo enlazar el entorno 'pos_cli.historial_ventas'. Detalle: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Anomalía interceptada al abrir el auditor de historial: {0}".format(e))  # Regla 6: .format()
        input("\nPresione Enter para continuar...")

def ejecutar_modulo_informes():
    """
    Acopla y arranca de manera aislada el panel analítico de informes de movimientos.
    """
    try:
        if not os.path.exists(RUTA_DB):
            print(Fore.YELLOW + "\n[!] Advertencia: Repositorio de datos ausente.")
            print("No existen registros comerciales ni balances que auditar.")
            input("\nPresione Enter para continuar...")
            return

        # Lazy Loading Estricto hacia el módulo analítico independiente src.informes
        from src.informes import mostrar_menu_informes
        mostrar_menu_informes(RUTA_DB)
    except ImportError as e:
        print(Fore.RED + "Error crítico: No se pudo enlazar el entorno 'src.informes'. Detalle: {0}".format(e))
        input("\nPresione Enter para continuar...")
    except Exception as e:
        print(Fore.RED + "Anomalía interceptada al abrir el panel de informes: {0}".format(e))
        input("\nPresione Enter para continuar...")

def mostrar_menu_principal():
    """
    Despliega la interfaz maestra por consola del Punto de Venta.
    Incorpora un banner institucional con letras macizas compactas (█)
    configuradas en color verde brillante sobre el fondo nativo de la terminal.
    """
    while True:
        try:
            limpiar_pantalla()

            # Definición de estilos: Letras macizas en Verde Brillante sin fondo
            estilo_letras = Fore.GREEN + Style.BRIGHT
            reseteo = Style.RESET_ALL

            # Renderizado de alta resolución para "SISTEMA CENTRAL - CLI"
            print(Fore.BLUE + "==========================================================")
            print(estilo_letras + "  ████  ██  ████  █████  █████  ██    ███   ████  " + reseteo)
            print(estilo_letras + "  ██    ██  ██      ██   ██     ████ ████  ██  ██ " + reseteo)
            print(estilo_letras + "   ███  ██   ███    ██   ████   ██ ██  ██  ██████ " + reseteo)
            print(estilo_letras + "     ██ ██     ██   ██   ██     ██     ██  ██  ██ " + reseteo)
            print(estilo_letras + "  ████  ██  ████    ██   █████  ██     ██  ██  ██ " + reseteo)
            print(estilo_letras + "                                                      " + reseteo)
            print(estilo_letras + "       ████  █████  ██  █  ██████  █████   ███    " + reseteo)
            print(estilo_letras + "      ██     ██     ███ █    ██    ██  █  ██  █   " + reseteo)
            print(estilo_letras + "      ██     ████   █████    ██    █████  ██  █   " + reseteo)
            print(estilo_letras + "      ██     ██     ██ ███    ██    ██  █  ██  █   " + reseteo)
            print(estilo_letras + "       ████  █████  ██  ██    ██    ██  █   ███    " + reseteo)
            print(Fore.BLUE + "==========================================================")
            
            # Formateo limpio con .format() inyectando los modificadores de colorama
            plantilla_titulo = " {0}{1:<41}{2} | {3}v2.0.6{2}"
            print(plantilla_titulo.format(Fore.GREEN, "SISTEMA OPERATIVO POS CENTRAL (CORE)", Style.RESET_ALL, Fore.YELLOW))  # Regla 6
            print(Fore.BLUE + "==========================================================")
            
            # Cuerpo de opciones estructurado
            print(" 1. Inicializar / Verificar Base de Datos")
            print(" 2. Registrar / Cargar Productos (Cargar)")
            print(" 3. Consultar Inventario (Leer)")
            print(" 4. Modificar Información de Productos (Editar)")
            print(" 5. Dar de Baja Productos o Tablas (Eliminar)")
            print(Fore.GREEN + " 6. Abrir Terminal de Ventas (POS Ventas)")
            print(Fore.GREEN + " 7. Consultar Historial de Transacciones y Ganancias")
            print(Fore.GREEN + " 8. Informes de movimiento (Dia, Semanal, Mes)")
            print(Fore.BLUE + "----------------------------------------------------------")
            print(Fore.RED + " 9. Salir del Sistema")
            print(Fore.BLUE + "----------------------------------------------------------")
            
            opcion = input("Seleccione una opción (1-9): ").strip()
            
            if opcion == "1":
                limpiar_pantalla()
                inicializar_base_de_datos()
            elif opcion == "2":
                limpiar_pantalla()
                ejecutar_modulo_carga()
            elif opcion == "3":
                limpiar_pantalla()
                ejecutar_modulo_consulta()
            elif opcion == "4":
                limpiar_pantalla()
                ejecutar_modulo_edicion()
            elif opcion == "5":
                limpiar_pantalla()
                ejecutar_modulo_eliminacion()
            elif opcion == "6":
                limpiar_pantalla()
                ejecutar_modulo_ventas_cli()
            elif opcion == "7":
                limpiar_pantalla()
                ejecutar_modulo_historial_ventas()
            elif opcion == "8":
                limpiar_pantalla()
                ejecutar_modulo_informes()
            elif opcion == "9":
                limpiar_pantalla()
                print("\nCerrando sesión en el sistema POS de forma segura. ¡Hasta pronto!")
                break
            else:
                print(Fore.YELLOW + "Opción no válida. Por favor, introduzca un dígito comprendido entre 1 y 9.")
                input("\nPresione Enter para reintentar...")
                
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n[!] Interrupción por teclado detectada (Ctrl+C). Finalizando flujos de manera segura...")
            break
        except Exception as e:
            print(Fore.RED + "\nSe ha capturado una anomalía crítica en el bucle maestro: {0}".format(e))  # Regla 6: .format()
            input("\nPresione Enter para restablecer la interfaz de forma controlada...")

if __name__ == "__main__":
    # Regla 7: Ejecución obligatoria de limpieza de terminal en el instante cero de inicialización
    limpiar_pantalla()
    mostrar_menu_principal()