"""
Módulo: pos_cli/menu_ventas.py
Descripción: Interfaz de usuario por consola (CLI) para el sistema de ventas.
             Pinta de manera interactiva el menú operativo, gestiona el carrito
             dinámico en memoria y calcula el vuelto antes de la persistencia.
             Flujo optimizado para desplegar el catálogo bajo demanda en la opción 1.
Licencia: MIT
"""

import os
import sys
from colorama import init, Fore, Style, Back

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

def renderizar_tabla_productos(lista_productos):
    """
    Dibuja una cuadrícula estructurada de texto en la terminal.
    Muestra de forma legible las columnas: ID, NOMBRE, DETALLE, PRECIO VENTA y STOCK.
    """
    try:
        print("\n" + "=" * 86)
        # Formato de cabecera con espaciados fijos explícitos (.format)
        plantilla_cabecera = "| {0:<5} | {1:<20} | {2:<25} | {3:<12} | {4:<6} |"
        print(plantilla_cabecera.format("ID", "PRODUCTO", "DETALLE", "P. VENTA", "STOCK"))
        print("-" * 86)

        if not lista_productos:
            print("| {0:<82} |".format("No se encontraron registros de productos disponibles."))
        else:
            plantilla_fila = "| {0:<5} | {1:<20} | {2:<25} | ${3:<11.2f} | {4:<6} |"
            for prod in lista_productos:
                id_p = prod[0]
                nom_p = prod[1][:20]       # Truncado visual a 20 caracteres
                det_p = prod[2] or "(Vacío)"
                det_p = det_p[:25]         # Truncado visual a 25 caracteres para mantener alineación
                vta_p = prod[4] if prod[4] is not None else 0.0
                stk_p = prod[7] if prod[7] is not None else 0

                print(plantilla_fila.format(id_p, nom_p, det_p, vta_p, stk_p))

        print("=" * 86 + "\n")
    except Exception as e:
        print("Anomalía interceptada al renderizar tabla visual: {0}".format(e))

def ejecutar_bucle_ventas(ruta_db):
    """
    Orquesta el ciclo de vida operativo de la CLI. Despliega un menú limpio
    y posterga la carga de productos hasta la selección explícita del operador.
    """
    try:
        # Repositorio temporal para los artículos seleccionados en la sesión actual
        carrito_actual = []

        while True:
            limpiar_consola_sistema()
            print(Fore.CYAN + "*" * 85)
            print("{0:^85}".format(Fore.CYAN + "SISTEMA DE VENTAS POS - INTERFAZ DE ALTA GAMA POR CONSOLA"))
            print(Fore.CYAN + "*" * 85)

            # Resumen en tiempo real del estado del carrito en la pantalla limpia principal
            print("\n Panel de Control Operativo:")
            print(" Items en Carrito Actual: {0} productos seleccionados.".format(len(carrito_actual)))
            print(Fore.YELLOW + "-" * 85)
            print(Fore.YELLOW + " [1]" + Style.RESET_ALL + " Buscar/Agregar Producto por ID o Nombre")
            print(Fore.YELLOW + " [2]" + Style.RESET_ALL + " Consolidar Transacción y Registrar Venta")
            print(Fore.YELLOW + " [3]" + Style.RESET_ALL + " Vaciar Carrito de Compras")
            print(Fore.YELLOW + " [0]" + Style.RESET_ALL + " Salir del Módulo POS CLI")
            print(Fore.YELLOW + "-" * 85)

            opcion = input("Seleccione una acción del menú operativo: ").strip()

            if opcion == "0":
                print("\nCerrando el entorno de consola de forma conforme. Hasta pronto.")
                break

            elif opcion == "1":
                limpiar_consola_sistema()
                print("--> Cargando Catálogo de Existencias en Tiempo Real...")

                # Regla 1: Lazy Loading del puente intermedio reubicado bajo demanda aquí
                from pos_cli.interfaz_cli import obtener_catalogo_completo
                inventario = obtener_catalogo_completo(ruta_db)

                if isinstance(inventario, str):
                    print("\n[!] Error crítico de infraestructura: No se pudo leer el repositorio.")
                    input("\nPresione Enter para reanudar...")
                    continue

                # El catálogo se renderiza únicamente dentro de este flujo de adición
                renderizar_tabla_productos(inventario)

                criterio = input("Ingrese el ID o Nombre del producto a buscar/agregar: ").strip()
                if not criterio:
                    continue

                from pos_cli.interfaz_cli import buscar_producto_por_criterio
                coincidencias = buscar_producto_por_criterio(ruta_db, criterio=criterio)

                if isinstance(coincidencias, str) or not coincidencias:
                    print("\n[!] No se encontraron productos bajo el criterio ingresado.")
                    input("Presione Enter para regresar al menú principal...")
                    continue

                limpiar_consola_sistema()
                print("--> Coincidencias Filtradas Detectadas:")
                renderizar_tabla_productos(coincidencias)

                if len(coincidencias) > 1:
                    id_seleccion = input("Se detectaron varios resultados. Ingrese el ID exacto: ").strip()
                else:
                    id_seleccion = str(coincidencias[0][0])

                producto_elegido = None
                for c in coincidencias:
                    if str(c[0]) == id_seleccion:
                        producto_elegido = c
                        break

                if not producto_elegido:
                    print("\n[!] Selección inválida o abortada.")
                    input("Presione Enter para regresar...")
                    continue

                try:
                    cant_str = input("Ingrese la cantidad de unidades a vender: ").strip()
                    cantidad = int(cant_str)
                    if cantidad <= 0:
                        print("\n[!] La cantidad debe ser un entero estrictamente mayor a cero.")
                        input("Presione Enter para regresar...")
                        continue
                    
                    if cantidad > producto_elegido[7]:
                        print("\n[!] Error: Stock disponible insuficiente ({0} unidades actuales).".format(producto_elegido[7]))
                        input("Presione Enter para regresar...")
                        continue

                except ValueError:
                    print("\n[!] Formato erróneo. Debe ingresar un valor numérico entero.")
                    input("Presione Enter para regresar...")
                    continue

                carrito_actual.append({
                    "id": producto_elegido[0],
                    "nombre": producto_elegido[1],
                    "cantidad": cantidad,
                    "precio": producto_elegido[4],
                    "costo_adquisicion": producto_elegido[3]
                })
                print("\n[+] Producto acoplado al carrito con éxito.")
                input("Presione Enter para actualizar panel...")

            elif opcion == "2":
                if not carrito_actual:
                    print("\n[!] Operación denegada: El carrito de compras se encuentra vacío.")
                    input("Presione Enter para regresar...")
                    continue

                limpiar_consola_sistema()
                print("=" * 60)
                print("{0:^60}".format("RESUMEN DE FACTURACIÓN TRANSACCIONAL"))
                print("=" * 60)
                total_factura = 0.0
                for item in carrito_actual:
                    sub = item["cantidad"] * item["precio"]
                    total_factura += sub
                    print(" - {0:<25} x{1:<4} Subtotal: ${2:<10.2f}".format(item["nombre"][:25], item["cantidad"], sub))
                print("-" * 60)
                print(" MONTO TOTAL LIQUIDO A COBRAR: ${0:.2f}".format(total_factura))
                print("=" * 60)

                confirmar = input("\n¿Confirmar el cobro y proceder al cálculo de efectivo? (s/n): ").strip().lower()
                if confirmar == "s":
                    vuelto_calculado = 0.0
                    proceder_registro = False
                    
                    while True:
                        try:
                            pago_str = input("\nIngrese el monto entregado por el cliente: $").strip()
                            if not pago_str:
                                print("[!] Entrada vacía. Especifique el dinero del cliente.")
                                continue
                                
                            pago_cliente = float(pago_str)
                            
                            if pago_cliente < total_factura:
                                saldo_pendiente = total_factura - pago_cliente
                                print("[!] Efectivo insuficiente. Faltan cobrar: ${0:.2f}".format(saldo_pendiente))
                                reintentar = input("¿Ingresar otro monto o abortar venta? (s/n): ").strip().lower()
                                if reintentar != "s":
                                    break
                                continue
                            
                            vuelto_calculado = pago_cliente - total_factura
                            
                            print("\n" + "=" * 45)
                            print("{0:^45}".format("DESGLOSE DE CAJA - ENTREGA DE CAMBIO"))
                            print("-" * 45)
                            print(" Total Facturado : ${0:<15.2f}".format(total_factura))
                            print(" Recibido Cliente: ${0:<15.2f}".format(pago_cliente))
                            print("-" * 45)
                            print(" VUELTO A ENTREGAR: ${0:<14.2f}".format(vuelto_calculado))
                            print("=" * 45 + "\n")
                            
                            input("Cambio despachado. Presione Enter para asentar la venta en la base de datos...")
                            proceder_registro = True
                            break
                            
                        except ValueError:
                            print("[!] Formato de moneda inválido. Use caracteres numéricos.")
                            continue
                    
                    if proceder_registro:
                        from pos_cli.interfaz_cli import procesar_transaccion_venta
                        status_transaccion = procesar_transaccion_venta(ruta_db, carrito_actual)

                        if status_transaccion == "VENTA_CONSOLIDADA_CON_EXITO":
                            print("\n[✔] Éxito: Transacción guardada en el histórico y stock decrementado.")
                            carrito_actual = []
                        else:
                            print("\n[X] Error: La base de datos rechazó la operación corporativa. Estado: {0}".format(status_transaccion))
                        input("Presione Enter para continuar...")
                    else:
                        print("\n[!] Operación de facturación suspendida por el operador.")
                        input("Presione Enter para regresar...")

            elif opcion == "3":
                carrito_actual = []
                print("\n[-] Carrito vaciado por completo.")
                input("Presione Enter para continuar...")

            else:
                print("\n[!] Opción no paramétrica. Seleccione un dígito válido del menú.")
                input("Presione Enter para continuar...")

    except Exception as e:
        print("Colapso interceptado en el bucle principal de la terminal POS: {0}".format(e))
        input("\nPresione Enter para reanudar el entorno operativo...")

if __name__ == "__main__":
    dir_actual = os.path.dirname(os.path.abspath(__file__))
    dir_raiz = os.path.dirname(dir_actual)
    banco_pruebas_db = os.path.join(dir_raiz, "datos.db")
    
    ejecutar_bucle_ventas(banco_pruebas_db)