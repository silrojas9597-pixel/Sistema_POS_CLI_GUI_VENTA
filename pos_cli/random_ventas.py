"""
Módulo: pos_cli/random_ventas.py
Descripción: Simulador estocástico de transacciones continuas (Módulo de Pruebas).
             Inyecta ventas aleatorias de 1 a 5 productos cada 60 segundos
             reutilizando la capa de control de interfaz_cli.py.
             Se detiene inmediatamente si el stock global disponible se agota.
Licencia: MIT
"""

import os
import sys

def limpiar_consola_sistema():
    """
    Limpia los flujos de la consola de comandos según el sistema operativo.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Ejecución mandatoria de limpieza al inicializar el módulo en memoria
limpiar_consola_sistema()

# Configuración del entorno de importación dinámico para preservar la independencia
directorios = os.path.dirname(os.path.abspath(__file__))
raiz = os.path.dirname(directorios)
if raiz not in sys.path:
    sys.path.insert(0, raiz)

def ejecutar_simulador_ventas(ruta_db):
    """
    Bucle cronométrico que extrae productos reales, arma un carrito de 1 a 5 elementos
    y procesa la facturación automatizada cada 1 minuto.
    Se detiene de forma absoluta con la leyenda 'stock cero' si no quedan existencias.
    """
    import time
    import random
    from colorama import init, Fore, Style
    from pos_cli.interfaz_cli import obtener_catalogo_completo, procesar_transaccion_venta

    # Inicialización de Colorama
    init(autoreset=True, strip=False)

    print("=====================================================================")
    print("  INICIALIZANDO SIMULADOR DE VENTAS CRONOMÉTRICAS (INTERVALO: 1 MIN)")
    print("=====================================================================")
    print("Ruta de base de datos activa: {0}".format(ruta_db))
    print("Presione Ctrl + C para detener el proceso de auditoría estocástica.\n")

    ciclo = 1
    try:
        while True:
            # 1. Extracción en caliente del catálogo vivo de la base de datos
            inventario = obtener_catalogo_completo(ruta_db)
            if isinstance(inventario, str):
                print(Fore.RED + "\n[X] Error crítico: No se pudo establecer sincronía con el catálogo.")
                sys.path.exit(1)

            # 2. Filtrado defensivo de productos que cuenten con stock mayor a cero
            productos_disponibles = []
            for prod in inventario:
                stock_actual = prod[7] if prod[7] is not None else 0
                if stock_actual > 0:
                    productos_disponibles.append(prod)

            # 3. Control Mandatorio de Parada Absoluta: Requisito estricto de Stock Cero
            if not productos_disponibles:
                print("\n" + "!" * 60)
                print("                        stock cero")
                print("!" * 60)
                print(Fore.YELLOW + "[!] Detención absoluta del sistema: No quedan productos con existencias en inventario.")
                break

            print("\n[Ciclo #{0}] Orquestando nueva cesta de compra simulada...".format(ciclo))

            # Determinar el tamaño del ticket (entre 1 y 5 productos distintos, o el máximo disponible)
            limite_items = min(5, len(productos_disponibles))
            cantidad_items = random.randint(1, limite_items)

            # Muestreo sin repetición para evitar duplicar productos en líneas separadas del mismo ticket
            items_seleccionados = random.sample(productos_disponibles, cantidad_items)
            carrito_simulado = []

            for prod in items_seleccionados:
                id_p = prod[0]
                nom_p = prod[1]
                costo_p = prod[3]
                precio_p = prod[4]
                stock_p = prod[7]

                # Cantidad aleatoria: mínimo 1, máximo 5 o el stock restante del ítem
                limite_unidades = min(5, stock_p)
                cantidad = random.randint(1, limite_unidades)

                carrito_simulado.append({
                    "id": id_p,
                    "nombre": nom_p,
                    "cantidad": cantidad,
                    "precio": precio_p,
                    "costo_adquisicion": costo_p
                })

            # 4. Inyección atómica a través del puente de la interfaz controladora existente
            status = procesar_transaccion_venta(ruta_db, carrito_simulado)

            if status == "VENTA_CONSOLIDADA_CON_EXITO":
                print(Fore.GREEN + "  [✔] Éxito: Transacción del Ciclo #{0} asentada de forma conforme.".format(ciclo))
                total_ticket = 0.0
                for item in carrito_simulado:
                    subtotal_linea = item["cantidad"] * item["precio"]
                    total_ticket += subtotal_linea
                    print("      - {0:<25} x{1:<3} Subtotal: ${2:<9.2f}".format(item["nombre"][:25], item["cantidad"], subtotal_linea))
                print("      TOTAL PROCESADO EN CAJA: ${0:.2f}".format(total_ticket))
            else:
                print(Fore.RED + "  [X] Fallo transaccional: La operación fue rechazada. Estado: {0}".format(status))

            print("-" * 69)
            print("Cronómetro en marcha. Esperando 1 minuto para el siguiente ciclo...")
            
            ciclo += 1
            time.sleep(60)

    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n\n[!] Operación interrumpida por el operador. Saliendo de forma segura.")
    except Exception as e:
        print(Fore.RED + "\n[X] Colapso crítico interceptado en el simulador: {0}".format(e))

if __name__ == "__main__":
    dir_actual = os.path.dirname(os.path.abspath(__file__))
    dir_raiz = os.path.dirname(dir_actual)
    banco_pruebas_db = os.path.join(dir_raiz, "datos.db")
    
    ejecutar_simulador_ventas(banco_pruebas_db)