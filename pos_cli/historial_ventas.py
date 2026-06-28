"""
Módulo: pos_cli/historial_ventas.py
Descripción: Interfaz de usuario y motor de consultas por consola (CLI) para
             auditar el historial de ventas, desgloses y ganancias reales.
             Incluye vistas expandidas agrupadas y flujos continuos detallados
             con totalizadores consolidados en tiempo real.
Licencia: MIT
"""

import os
import sys
from colorama import init, Fore, Style, Back

# Inicialización segura de controladores ANSI de terminal
init(autoreset=True, strip=False)

def limpiar_consola_sistema():
    """
    Limpia los flujos de la consola de comandos según el sistema operativo.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Regla 7: Ejecución mandatoria de limpieza al inicializar el módulo en memoria
limpiar_consola_sistema()

# Configuración del entorno de importación dinámico para preservar la independencia
directorio_actual = os.path.dirname(os.path.abspath(__file__))
directorio_raiz = os.path.dirname(directorio_actual)
if directorio_raiz not in sys.path:
    sys.path.insert(0, directorio_raiz)

def consultar_cabeceras_globales(db_path):
    """
    Extrae la totalidad de los registros de la tabla ventas de forma perezosa
    incorporando mediante agregación relacional el detalle agrupado de ítems y
    la sumatoria atómica del stock vendido (Vista Expandida).
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        if not os.path.exists(db_path):
            return "ERR_BASE_DATOS_INEXISTENTE"
            
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Consulta relacional con funciones de agregación nativas para la vista expandida
        sql = """
            SELECT 
                v.id, 
                v.total, 
                v.creado_en,
                GROUP_CONCAT(p.nombre || ' (x' || d.cantidad || ')', ', ') AS detalle,
                SUM(d.cantidad) AS stock_vendido
            FROM ventas v
            LEFT JOIN detalles_ventas d ON v.id = d.venta_id
            LEFT JOIN productos p ON d.producto_id = p.id
            GROUP BY v.id
            ORDER BY v.id DESC;
        """
        cursor.execute(sql)
        return cursor.fetchall()
        
    except sqlite3.Error as e:
        print("Anomalía SQL detectada al leer cabeceras avanzadas: {0}".format(e))
        return []
    except Exception as e:
        print("Anomalía defensiva interceptada al leer cabeceras avanzadas: {0}".format(e))
        return []
    finally:
        if conexion:
            conexion.close()

def consultar_detalles_por_ticket(db_path, venta_id):
    """
    Realiza un JOIN relacional para extraer los artículos específicos de un ticket,
    incluyendo el nombre del producto guardado históricamente en la base de datos.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        sql = """
            SELECT d.producto_id, p.nombre, d.cantidad, d.precio_unitario, d.total_linea 
            FROM detalles_ventas d
            INNER JOIN productos p ON d.producto_id = p.id
            WHERE d.venta_id = ?
            ORDER BY d.id ASC;
        """
        cursor.execute(sql, (venta_id,))
        return cursor.fetchall()
        
    except sqlite3.Error as e:
        print("Anomalía SQL detectada al leer desglose: {0}".format(e))
        return []
    except Exception as e:
        print("Anomalía defensiva interceptada al leer desglose: {0}".format(e))
        return []
    finally:
        if conexion:
            conexion.close()

def consultar_flujo_lineal_detallado(db_path):
    """
    Extrae un flujo plano y continuo de todos los artículos vendidos en el sistema,
    desenrollando las ventas para mostrar los atributos de producto específicos (detalle BD).
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        if not os.path.exists(db_path):
            return "ERR_BASE_DATOS_INEXISTENTE"
            
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        # Extracción relacional lineal para desenrollar las transacciones y leer p.detalle
        sql = """
            SELECT 
                d.venta_id,
                v.creado_en,
                p.nombre,
                p.detalle,
                d.cantidad,
                d.total_linea
            FROM detalles_ventas d
            INNER JOIN ventas v ON d.venta_id = v.id
            INNER JOIN productos p ON d.producto_id = p.id
            ORDER BY v.id DESC, d.id ASC;
        """
        cursor.execute(sql)
        return cursor.fetchall()
        
    except sqlite3.Error as e:
        print("Anomalía SQL detectada al leer flujo lineal detallado: {0}".format(e))
        return []
    except Exception as e:
        print("Anomalía defensiva interceptada al leer flujo lineal: {0}".format(e))
        return []
    finally:
        if conexion:
            conexion.close()

def calcular_informe_ganancias(db_path):
    """
    Calcula mediante funciones agregadas de agregación SQL el total facturado,
    el costo total de adquisición de los bienes y el margen neto de beneficio real.
    """
    import sqlite3  # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        if not os.path.exists(db_path):
            return None
            
        conexion = sqlite3.connect(db_path)
        cursor = conexion.cursor()
        
        sql = """
            SELECT 
                SUM(d.cantidad * d.precio_unitario),
                SUM(d.cantidad * p.precio_adquisicion),
                SUM(d.cantidad * (d.precio_unitario - p.precio_adquisicion))
            FROM detalles_ventas d
            INNER JOIN productos p ON d.producto_id = p.id;
        """
        cursor.execute(sql)
        resultado = cursor.fetchone()
        
        if resultado and resultado[0] is not None:
            return {
                "ingresos": float(resultado[0]),
                "costos": float(resultado[1]),
                "ganancias": float(resultado[2])
            }
        else:
            return {"ingresos": 0.0, "costos": 0.0, "ganancias": 0.0}
            
    except sqlite3.Error as e:
        print("Anomalía SQL detectada en el cálculo de métricas financieras: {0}".format(e))
        return None
    except Exception as e:
        print("Anomalía defensiva interceptada en el cálculo contable: {0}".format(e))
        return None
    finally:
        if conexion:
            conexion.close()

def mostrar_historial_interactivo(db_path):
    """
    Bucle principal interactivo para la navegación del módulo de auditoría de ventas.
    """
    try:
        while True:
            limpiar_consola_sistema()
            print(Fore.CYAN + "*" * 125)
            print("{0:^125}".format(Fore.CYAN + "MÓDULO DE AUDITORÍA E HISTORIAL DE VENTAS POS - CLI"))
            print(Fore.CYAN + "*" * 125)
            print(Fore.YELLOW + " [1]" + Style.RESET_ALL + " Listar Resumen Global de Tickets Emitidos (Vista Expandida)")
            print(Fore.YELLOW + " [2]" + Style.RESET_ALL + " Consultar Desglose y Artículos de un Ticket Específico")
            print(Fore.YELLOW + " [3]" + Style.RESET_ALL + " Desplegar Informe Ejecutivo de Ganancias Acumuladas")
            print(Fore.YELLOW + " [4]" + Style.RESET_ALL + " Consultar Detalle de la Venta (Flujo Continuo de Artículos)")
            print(Fore.YELLOW + " [0]" + Style.RESET_ALL + " Regresar al Menú Anterior")
            print(Fore.CYAN + "-" * 125)
            
            opcion = input("Seleccione una opción de consulta: ").strip()
            
            if opcion == "0":
                print("\nCerrando panel de auditoría de forma conforme.")
                break
                
            elif opcion == "1":
                limpiar_consola_sistema()
                print("=" * 120)
                print("{0:^120}".format("REPORTE HISTÓRICO GLOBAL DE COMPROBANTES CON AUDITORÍA DE ÍTEMS"))
                print("=" * 120)
                
                tickets = consultar_cabeceras_globales(db_path)
                
                if tickets == "ERR_BASE_DATOS_INEXISTENTE" or not tickets:
                    print("| {0:<116} |".format("No existen registros de ventas registrados en el repositorio."))
                else:
                    plantilla_cabecera = "| {0:<10} | {1:<15} | {2:<22} | {3:<48} | {4:<9} |"
                    print(plantilla_cabecera.format("NRO TICKET", "TOTAL LIQUIDADO", "FECHA / HORA REGISTRO", "DETALLE DE ARTÍCULOS", "STK VEND"))
                    print("-" * 120)
                    
                    plantilla_fila = "| {0:<10} | ${1:<14.2f} | {2:<22} | {3:<48} | {4:<9} |"
                    for tk in tickets:
                        id_t = tk[0]
                        total_t = tk[1]
                        fecha_t = tk[2]
                        det_t = tk[3] or "(Sin artículos)"
                        det_t = det_t[:48]  
                        stock_t = tk[4] if tk[4] is not None else 0
                        
                        print(plantilla_fila.format(id_t, total_t, fecha_t, det_t, stock_t))
                        
                print("=" * 120)
                input("\nPresione Enter para regresar al menú de reportes...")
                
            elif opcion == "2":
                id_str = input("\nIngrese el número (ID) del ticket a auditar: ").strip()
                if not id_str or not id_str.isdigit():
                    print(Fore.RED + "[!] Error: Debe especificar un número de ticket entero válido.")
                    input("Presione Enter para reintentar...")
                    continue
                    
                id_ticket = int(id_str)
                desglose = consultar_detalles_por_ticket(db_path, id_ticket)
                
                limpiar_consola_sistema()
                print("=" * 80)
                print("{0:^80}".format("AUDITORÍA DE ARTÍCULOS - TICKET NRO: {0}".format(id_ticket)))
                print("=" * 80)
                
                if not desglose:
                    print("| {0:<76} |".format("El ticket no posee desgloses o no existe en el histórico."))
                else:
                    plantilla_cabecera_det = "| {0:<8} | {1:<30} | {2:<10} | {3:<10} | {4:<10} |"
                    print(plantilla_cabecera_det.format("ID PROD", "DESCRIPCIÓN ARTÍCULO", "CANTIDAD", "P. UNIT", "SUBTOTAL"))
                    print("-" * 80)
                    
                    plantilla_fila_det = "| {0:<8} | {1:<30} | {2:<10} | ${3:<9.2f} | ${4:<9.2f} |"
                    total_reconstruido = 0.0
                    
                    for item in desglose:
                        id_p = item[0]
                        nom_p = item[1][:30]
                        cant_p = item[2]
                        prec_p = item[3]
                        sub_p = item[4]
                        total_reconstruido += sub_p
                        
                        print(plantilla_fila_det.format(id_p, nom_p, cant_p, prec_p, sub_p))
                        
                    print("-" * 80)
                    print(" Monto Consolidado del Ticket Auditado: ${0:.2f}".format(total_reconstruido))
                    
                print("=" * 80)
                input("\nPresione Enter para regresar al menú de reportes...")
                
            elif opcion == "3":
                limpiar_consola_sistema()
                print("=" * 60)
                print("{0:^60}".format("INFORME EJECUTIVO DE METRICAS FINANCIERAS (VALOR NETO)"))
                print("=" * 60)
                
                metricas = calcular_informe_ganancias(db_path)
                
                if not metricas:
                    print(Fore.RED + "[!] Error: No se pudo procesar la matriz contable.")
                else:
                    print(" (+) VOLUMEN BRUTO FACTURADO : ${0:<15.2f}".format(metricas["ingresos"]))
                    print(" (-) COSTOS DE ADQUISICIÓN    : ${0:<15.2f}".format(metricas["costos"]))
                    print("-" * 60)
                    print(" (=) EXCEDENTE / GANANCIA NETA: ${0:<15.2f}".format(metricas["ganancias"]))
                    
                print("=" * 60)
                input("\nPresione Enter para regresar al menú de reportes...")
                
            elif opcion == "4":
                limpiar_consola_sistema()
                print("=" * 125)
                print("{0:^125}".format("FLUJO LINEAL CONTINUO DE ARTÍCULOS VENDIDOS CON DETALLE COMERCIAL"))
                print("=" * 125)
                
                flujo = consultar_flujo_lineal_detallado(db_path)
                
                if flujo == "ERR_BASE_DATOS_INEXISTENTE" or not flujo:
                    print("| {0:<121} |".format("No existen desgloses históricos de ventas registrados en el repositorio."))
                else:
                    plantilla_cabecera_flujo = "| {0:<8} | {1:<20} | {2:<25} | {3:<38} | {4:<5} | {5:<10} |"
                    print(plantilla_cabecera_flujo.format("TICKET", "FECHA / HORA", "PRODUCTO", "DETALLE COMERCIAL (BD)", "CANT", "TOTAL LÍN"))
                    print("-" * 125)
                    
                    plantilla_fila_flujo = "| {0:<8} | {1:<20} | {2:<25} | {3:<38} | {4:<5} | ${5:<9.2f} |"
                    total_general_flujo = 0.0  # Acumulador matemático global
                    
                    for item in flujo:
                        v_id = item[0]
                        fecha = item[1]
                        prod_nom = item[2][:25]
                        prod_det = item[3] or "(Sin especificación)"
                        prod_det = prod_det[:38]  
                        cant = item[4]
                        t_linea = item[5]
                        total_general_flujo += t_linea
                        
                        print(plantilla_fila_flujo.format(v_id, fecha, prod_nom, prod_det, cant, t_linea))
                        
                    print("-" * 125)
                    # Inyección simétrica del totalizador alineado con la última columna
                    print("| {0:<8} | {1:<20} | {2:<25} | {3:<38} | {4:<5} | ${5:<9.2f} |".format(
                        "", "", "", "TOTAL CONSOLIDADO DEL FLUJO:", "", total_general_flujo
                    ))
                        
                print("=" * 125)
                input("\nPresione Enter para regresar al menú de reportes...")
                
            else:
                print(Fore.RED + "\n[!] Opción no paramétrica. Seleccione un dígito del menú.")
                input("Presione Enter para continuar...")
                
    except Exception as e:
        print("Colapso interceptado en el bucle de auditoría de ventas: {0}".format(e))
        input("\nPresione Enter para reanudar...")

if __name__ == "__main__":
    dir_actual = os.path.dirname(os.path.abspath(__file__))
    dir_raiz = os.path.dirname(dir_actual)
    banco_pruebas_db = os.path.join(dir_raiz, "datos.db")
    
    mostrar_historial_interactivo(banco_pruebas_db)