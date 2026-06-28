"""
Módulo: pos_cli/interfaz_cli.py
Descripción: Controlador y puente de datos de alta gama para la terminal (CLI).
             Mapea las solicitudes de la interfaz de consola comunicándose
             de forma desacoplada con las funciones reales de 'src/leer_tabla.py'
             y las transacciones locales de 'pos_cli/transacciones_db.py'.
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

# Configuración del entorno de importación dinámico para preservar la independencia
directorio_actual = os.path.dirname(os.path.abspath(__file__))
directorio_raiz = os.path.dirname(directorio_actual)
if directorio_raiz not in sys.path:
    sys.path.insert(0, directorio_raiz)

def obtener_catalogo_completo(ruta_db):
    """
    Invoca perezosamente el generador relacional 'obtener_productos_lazy' 
    para extraer la totalidad de los registros de la tabla productos.
    Consolida las filas iteradas en una lista limpia para la vista.
    """
    try:
        # Regla 1: Lazy Loading estricto de la función real de tu infraestructura
        from src.leer_tabla import obtener_productos_lazy
        
        cargador = obtener_productos_lazy(ruta_db)
        lista_productos = []
        
        if cargador:
            while True:
                try:
                    producto = next(cargador)
                    lista_productos.append(producto)
                except StopIteration:
                    break
                except Exception as e:
                    print("Anomalía al iterar fila en el puente CLI: {0}".format(e))
                    continue
                    
        return lista_productos
        
    except Exception as e:
        print("Anomalía defensiva interceptada al leer catálogo CLI: {0}".format(e))
        return "FALLO_INFRAESTRUCTURA_LECTURA"

def buscar_producto_por_criterio(ruta_db, criterio):
    """
    Analiza la entrada de consola. Si es un dígito, usa 'obtener_producto_por_id'.
    Si es texto, usa 'obtener_productos_por_nombre', adaptando la tupla de 8 columnas
    para mantener simetría con el formato extendido de 10 columnas de la vista.
    """
    try:
        cadena_limpia = str(criterio).strip()
        if not cadena_limpia:
            return []

        # Rama A: Búsqueda exacta por ID único de registro
        if cadena_limpia.isdigit():
            id_buscado = int(cadena_limpia)
            
            # Regla 1: Lazy Loading aplicado bajo demanda
            from src.leer_tabla import obtener_producto_por_id
            producto = obtener_producto_por_id(ruta_db, id_buscado)
            
            if producto and not isinstance(producto, str):
                return [producto]
            return []

        # Rama B: Búsqueda parcial por Nombre de Producto
        else:
            # Regla 1: Lazy Loading de la función de búsqueda por texto
            from src.leer_tabla import obtener_productos_por_nombre
            resultados = obtener_productos_por_nombre(ruta_db, cadena_limpia)
            
            if isinstance(resultados, str) or not resultados:
                return []
                
            # Normalización defensiva de índices:
            lista_normalizada = []
            for prod in resultados:
                if len(prod) == 8:
                    fila_completa = (
                        prod[0], prod[1], prod[2], prod[3], 
                        prod[4], prod[5], prod[6], prod[7], 
                        None, None
                    )
                    lista_normalizada.append(fila_completa)
                else:
                    lista_normalizada.append(prod)
                    
            return lista_normalizada

    except Exception as e:
        print("Anomalía defensiva interceptada en el filtro dinámico CLI: {0}".format(e))
        return "FALLO_FILTRADO_CRITERIO"

def procesar_transaccion_venta(ruta_db, carrito_compras):
    """
    Orquesta la persistencia histórica de una transacción de venta consumiendo
    el módulo interno pos_cli/transacciones_db.py de forma desacoplada de src/.
    """
    try:
        if not carrito_compras:
            return "ERROR_CARRITO_VACIO"

        monto_total_venta = 0.0
        for item in carrito_compras:
            monto_total_venta += float(item["cantidad"]) * float(item["precio"])

        # Regla 1: Lazy Loading del submódulo local transaccional recién creado
        from pos_cli.transacciones_db import (
            insertar_cabecera_venta, 
            insertar_detalle_linea, 
            actualizar_stock_decremento
        )

        # Guardar la cabecera global en la tabla ventas
        id_venta_emitida = insertar_cabecera_venta(ruta_db, monto_total_venta)
        if id_venta_emitida == "FALLO_SQL" or id_venta_emitida == "FALLO_INTERNO":
            return "FALLO_CREACION_CABECERA"

        # ====================================================================
        # VOLCADO DE RENGLONES CON PERSISTENCIA DE COSTO
        # ====================================================================
        for elemento in carrito_compras:
            id_prod = elemento["id"]
            cantidad_solicitada = int(elemento["cantidad"])
            precio_aplicado = float(elemento["precio"])
            costo_aplicado = float(elemento["costo_adquisicion"]) # <- Extracción en memoria

            # Pasamos el costo real de adquisición como último argumento
            resultado_detalle = insertar_detalle_linea(
                ruta_db, 
                id_venta_emitida, 
                id_prod, 
                cantidad_solicitada, 
                precio_aplicado,
                costo_aplicado # <- Sincronización hacia transacciones_db
            )
            if resultado_detalle != "INSERCION_DETALLE_CONFORME":
                return "ERR_TRANSACCIONAL_EN_DETALLES"

            # Reducción física del inventario
            resultado_stock = actualizar_stock_decremento(ruta_db, id_prod, cantidad_solicitada)
            if resultado_stock != "STOCK_DECREMENTADO_CON_EXITO":
                return "ERR_ACTUALIZACION_INVENTARIO_FISICO"

        return "VENTA_CONSOLIDADA_CON_EXITO"

    except Exception as e:
        print("Colapso crítico interceptado durante el procesamiento de la venta: {0}".format(e))
        return "ERROR_INTERNO_TRANSACCION"