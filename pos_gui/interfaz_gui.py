"""
Módulo: interfaz_gui.py (Dentro de pos_gui/)
Descripción: Puente de aislamiento y traductor de datos para el entorno GUI.
             Encapsula la comunicación con los submódulos de persistencia (src/)
             mediante Lazy Loading estricto y programación defensiva robusta.
             Garantiza la inmunidad del entorno gráfico ante fallos de la DB.
Licencia: MIT
"""

import os

# Nota de Arquitectura: No se realizan importaciones globales de 'src.' en la cabecera
# para cumplir estrictamente con la Regla 1 (Lazy Loading) y optimizar la carga de la GUI.

def obtener_ruta_base_datos():
    """
    Resuelve de manera dinámica e independiente la ubicación del repositorio SQLite
    dentro de la infraestructura raíz del proyecto central.
    """
    try:
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        # Subir un nivel para apuntar a la raíz del proyecto (TOTALcapri)
        directorio_raiz = os.path.dirname(directorio_actual)
        return os.path.join(directorio_raiz, "datos.db")
    except Exception:
        # Retorno de contingencia por si falla la resolución de la ruta absoluta
        return "datos.db"

def consultar_inventario_completo():
    """
    Extrae la lista completa de productos registrados de manera perezosa y defensiva.
    Retorna una lista de tuplas/diccionarios o una lista vacía ante excepciones.
    """
    ruta_db = obtener_ruta_base_datos()
    if not os.path.exists(ruta_db):
        return []

    try:
        # Regla 1: Lazy Loading Estricto bajo demanda
        from src.leer_tabla import obtener_todos_los_productos
        
        # Invocación al núcleo persistente
        productos = obtener_todos_los_productos(ruta_db)
        if productos is not None:
            return productos
        return []
    except ImportError as e:
        # Intercepción defensiva de fallos en el árbol de dependencias modulares
        print("[GUI-BRIDGE-ERROR] No se pudo localizar el módulo 'src.leer_tabla'. Detalle: {0}".format(e))
        return []
    except Exception as e:
        # Inmunidad ante fallos anómalos o bloqueos de concurrencia en SQLite
        print("[GUI-BRIDGE-ERROR] Error crítico al consultar inventario: {0}".format(e))
        return []

def buscar_producto_por_criterio(criterio):
    """
    Filtra los registros de la base de datos basándose en una cadena de búsqueda
    (ID o Nombre del producto), ideal para el filtrado en tiempo real en la GUI.
    """
    ruta_db = obtener_ruta_base_datos()
    if not criterio or not os.path.exists(ruta_db):
        return []

    try:
        # Regla 1: Lazy Loading Estricto para optimización de memoria
        from src.leer_tabla import obtener_producto_por_id, buscar_producto_dinamico

        # Si el criterio es numérico, consultamos por ID y devolvemos una lista homogénea
        if criterio.isdigit():
            producto = obtener_producto_por_id(ruta_db, int(criterio))
            if not producto:
                return []
            # Mapear a la forma esperada por el consumo de la GUI: (id, detalle, precio_venta, stock)
            return [(producto[0], producto[2], producto[4], producto[7])]

        # Si no es numérico, consultamos por nombre o detalle usando búsqueda dinámica
        productos = buscar_producto_dinamico(ruta_db, criterio, limite=10)
        resultados = []
        for p in productos:
            try:
                resultados.append((p[0], p[2], p[4], p[7]))
            except Exception:
                continue
        return resultados
    except ImportError as e:
        print("[GUI-BRIDGE-ERROR] No se pudo cargar el módulo de búsquedas. Detalle: {0}".format(e))
        return []
    except Exception as e:
        print("[GUI-BRIDGE-ERROR] Excepción capturada en filtrado interactivo: {0}".format(e))
        return []

def buscar_productos_para_autocompletado(termino, limite=8):
    """
    Interfaz ligera para el autocompletado del GUI. Retorna lista de tuples
    (id, nombre, detalle, precio_venta, stock) limitadas por `limite`.
    """
    try:
        from src.leer_tabla import buscar_producto_dinamico
        ruta_db = obtener_ruta_base_datos()
        resultados = buscar_producto_dinamico(ruta_db, termino, limite=limite)
        salida = []
        for r in resultados:
            try:
                salida.append((r[0], r[1], r[2], r[4], r[7]))
            except Exception:
                continue
        return salida
    except Exception as e:
        print("[GUI-BRIDGE-ERROR] Fallo en autocompletado: {0}".format(e))
        return []

def procesar_registro_producto(id_producto, nombre, precio, stock):
    """
    Valida y transmite los datos recolectados por los formularios gráficos hacia
    el módulo de carga del núcleo. Devuelve un estado booleano y un mensaje aclaratorio.
    """
    ruta_db = obtener_ruta_base_datos()
    
    try:
        # Regla 1: Lazy Loading Estricto
        from src.cargar_tabla import insertar_nuevo_producto
        
        # Ejecución defensiva dentro del núcleo
        exito, mensaje = insertar_nuevo_producto(ruta_db, id_producto, nombre, precio, stock)
        return exito, mensaje
    except ImportError as e:
        msg = "Error de infraestructura: Módulo 'cargar_tabla' no disponible. Detalle: {0}".format(e)
        return False, msg
    except Exception as e:
        msg = "Anomalía interceptada al procesar el registro gráfico: {0}".format(e)
        return False, msg

def procesar_modificacion_producto(id_producto, campo_a_cambiar, nuevo_valor):
    """
    Modifica de manera selectiva y precisa un atributo de un producto en el inventario.
    Evita colapsos de interfaz mediante el aislamiento total de excepciones.
    """
    ruta_db = obtener_ruta_base_datos()
    
    try:
        # Regla 1: Lazy Loading Estricto
        from src.editar_tabla import actualizar_atributo_producto
        
        exito, mensaje = actualizar_atributo_producto(ruta_db, id_producto, campo_a_cambiar, nuevo_valor)
        return exito, mensaje
    except ImportError as e:
        msg = "Error de infraestructura: Módulo 'editar_tabla' no disponible. Detalle: {0}".format(e)
        return False, msg
    except Exception as e:
        msg = "Anomalía interceptada en la edición desde interfaz: {0}".format(e)
        return False, msg

def procesar_eliminacion_producto(id_producto):
    """
    Comunica la orden de baja de un producto hacia el módulo de eliminación del Core.
    """
    ruta_db = obtener_ruta_base_datos()
    
    try:
        # Regla 1: Lazy Loading Estricto
        from src.eliminar_tabla import eliminar_registro_por_id
        
        exito, mensaje = eliminar_registro_por_id(ruta_db, id_producto)
        return exito, mensaje
    except ImportError as e:
        msg = "Error de infraestructura: Módulo 'eliminar_tabla' no disponible. Detalle: {0}".format(e)
        return False, msg
    except Exception as e:
        msg = "Anomalía interceptada en la remoción desde interfaz: {0}".format(e)
        return False, msg

def registrar_transaccion_venta(total_venta, lista_detalles):
    """
    Registra de forma atómica y segura una venta completa en la base de datos.
    Inserta la cabecera en 'ventas', cada renglón en 'detalles_ventas' capturando
    dinámicamente el precio_adquisicion actual del producto como costo histórico,
    y descuenta el stock correspondiente de la tabla 'productos'.
    Retorna una tupla (exito, mensaje).
    """
    import sqlite3  # Regla 1: Importación perezosa local
    
    ruta_db = obtener_ruta_base_datos()
    conexion = None
    exito = False
    mensaje = ""
    
    try:
        conexion = sqlite3.connect(ruta_db)
        # Habilitar soporte de claves foráneas
        conexion.execute("PRAGMA foreign_keys = ON;")
        cursor = conexion.cursor()
        
        # 1. Insertar la cabecera de la venta
        sql_venta = "INSERT INTO ventas (total) VALUES (?)"
        cursor.execute(sql_venta, (float(total_venta),))
        
        # Capturar el ID único generado para la venta
        id_venta_generado = cursor.lastrowid
        
        # 2. Preparar sentencias para la búsqueda de costo e inserción de detalles
        sql_buscar_costo = "SELECT precio_adquisicion FROM productos WHERE id = ?"
        sql_detalle = (
            "INSERT INTO detalles_ventas "
            "(venta_id, producto_id, cantidad, precio_unitario, costo_unitario_historico) "
            "VALUES (?, ?, ?, ?, ?)"
        )
        
        # NUEVA SENTENCIA: Preparación del descuento de inventario
        sql_actualizar_stock = "UPDATE productos SET stock_disponible = stock_disponible - ? WHERE id = ?"
        
        # Iterar el carrito enviado por el modulo_ventas
        for item in lista_detalles:
            id_prod = int(item["producto_id"])
            cantidad_vendida = int(item["cantidad"])
            
            # Consulta interna: Extraer el costo de adquisición vigente en este segundo
            cursor.execute(sql_buscar_costo, (id_prod,))
            fila_producto = cursor.fetchone()
            costo_actual = float(fila_producto[0]) if fila_producto else 0.0
            
            # Insertar la línea de detalle con su respectivo costo histórico
            cursor.execute(sql_detalle, (
                int(id_venta_generado),
                id_prod,
                cantidad_vendida,
                float(item["precio_unitario"]),
                costo_actual
            ))
            
            # =========================================================================
            # ACTUALIZACIÓN EN EL LOOP: Ejecución del descuento de stock disponible
            # =========================================================================
            cursor.execute(sql_actualizar_stock, (cantidad_vendida, id_prod))
            
        # Consolidar la operación completa si no hubo fallos intermedios
        conexion.commit()
        exito = True
        mensaje = "Transacción guardada con éxito bajo el ID: {0}".format(id_venta_generado)
        
    except sqlite3.Error as err_sql:
        if conexion:
            conexion.rollback()
        mensaje = "Fallo de base de datos en la transacción: {0}".format(err_sql)
        exito = False
    except Exception as e:
        if conexion:
            conexion.rollback()
        mensaje = "Anomalía crítica inesperada en el puente: {0}".format(e)
        exito = False
    finally:
        if conexion:
            conexion.close()
            
    return exito, mensaje

def consultar_historial_ventas():
    """
    Extrae la lista consolidada de ventas reales desde la base de datos.
    Une la cabecera con sus líneas agregando la cantidad de artículos totales.
    Retorna una lista de tuplas (id, creado_en, cantidad_articulos, total) o lista vacía.
    """
    import sqlite3  # Regla 1: Importación perezosa local para optimizar rendimiento
    
    ruta_db = obtener_ruta_base_datos()
    conexion = None
    registros = []
    
    try:
        conexion = sqlite3.connect(ruta_db)
        cursor = conexion.cursor()
        
        # Sentencia SQL con agregación (SUM) para empaquetar el historial
        sentencia = (
            "SELECT v.id, v.creado_en, SUM(d.cantidad) AS total_articulos, v.total "
            "FROM ventas v "
            "LEFT JOIN detalles_ventas d ON v.id = d.venta_id "
            "GROUP BY v.id "
            "ORDER BY v.id DESC"
        )
        
        cursor.execute(sentencia)
        registros = cursor.fetchall()
        
    except Exception as e:
        print("[DB-ERROR] Fallo al consultar el histórico de caja: {0}".format(e))
        registros = []
    finally:
        if conexion:
            conexion.close()
            
    return registros

def obtener_balance_diario():
    """
    Calcula el balance financiero del día en curso: 
    1. Total de Ventas.
    2. Retorno de costo (sumatoria de los costos históricos de los productos vendidos).
    3. Beneficio neto (Ganancia = Venta - Costo).
    """
    import sqlite3  # Regla de importación perezosa
    
    ruta_db = obtener_ruta_base_datos()
    
    try:
        conexion = sqlite3.connect(ruta_db)
        cursor = conexion.cursor()
        
        # SQL optimizado para sumar el total facturado y el costo real de los productos vendidos hoy
        sql = """
        SELECT 
            SUM(v.total) as total_ventas,
            SUM(d.cantidad * d.costo_unitario_historico) as total_costo
        FROM ventas v
        JOIN detalles_ventas d ON v.id = d.venta_id
        WHERE date(v.creado_en) = date('now')
        """
        cursor.execute(sql)
        res = cursor.fetchone()
        
        # Limpieza de valores nulos (en caso de que no haya ventas hoy)
        total_ventas = float(res[0]) if res[0] is not None else 0.0
        total_costo = float(res[1]) if res[1] is not None else 0.0
        ganancia = total_ventas - total_costo
        
        conexion.close()
        return total_ventas, total_costo, ganancia
        
    except Exception as e:
        print("[DB-ERROR] Fallo al calcular el balance diario: {0}".format(e))
        return 0.0, 0.0, 0.0
    
def listar_archivos_disponibles(tipo_informe):
    """
    Escanea el directorio correspondiente al tipo de informe y retorna 
    una lista de los archivos .json encontrados.
    
    tipo_informe: str ('diario', 'semanal', 'mensual')
    Retorna: (bool, lista_archivos_o_mensaje_error)
    """
    import os
    try:
        # Resolución dinámica de la ruta raíz
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_raiz = os.path.dirname(directorio_actual)
        carpeta_objetivo = os.path.join(directorio_raiz, "informes", "info_{0}".format(tipo_informe))

        if not os.path.exists(carpeta_objetivo):
            return False, "Directorio no encontrado: {0}".format(carpeta_objetivo)

        # Listado filtrado por extensión
        archivos = [f for f in os.listdir(carpeta_objetivo) if f.endswith('.json')]
        
        if not archivos:
            return False, "No se encontraron reportes en la categoría: {0}".format(tipo_informe)
            
        return True, archivos

    except Exception as e:
        return False, "Fallo al escanear directorio: {0}".format(e)


def leer_contenido_json_especifico(tipo_informe, nombre_archivo):
    """
    Realiza la lectura segura de un archivo .json específico tras haber
    sido seleccionado por el operador.
    
    Retorna: (bool, datos_o_mensaje_error)
    """
    import os
    import json
    try:
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_raiz = os.path.dirname(directorio_actual)
        ruta_archivo = os.path.join(directorio_raiz, "informes", "info_{0}".format(tipo_informe), nombre_archivo)

        if not os.path.exists(ruta_archivo):
            return False, "El archivo seleccionado no existe en el sistema."

        with open(ruta_archivo, 'r', encoding='utf-8') as archivo_json:
            datos = json.load(archivo_json)
            return True, datos

    except Exception as e:
        return False, "Error de E/S al decodificar el reporte: {0}".format(e)

def ejecutar_cierre_caja_diario():
    """
    Extrae de forma atómica todas las transacciones del día actual desde la DB,
    construye la infraestructura de directorios y exporta un JSON estructurado
    que es 100% compatible con el VisorJSONGUI.
    
    Retorna: (bool, mensaje_resultado)
    """
    import os
    import json
    import sqlite3
    from datetime import datetime

    try:
        # 1. Resolver rutas y crear carpetas si no existen
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_raiz = os.path.dirname(directorio_actual)
        
        carpeta_informes = os.path.join(directorio_raiz, "informes")
        carpeta_diaria = os.path.join(carpeta_informes, "info_diario")
        
        os.makedirs(carpeta_diaria, exist_ok=True)
        os.makedirs(os.path.join(carpeta_informes, "info_semanal"), exist_ok=True)
        os.makedirs(os.path.join(carpeta_informes, "info_mensual"), exist_ok=True)

        # 2. Conectar a SQLite para extraer detalles profundos solo del día actual
        from pos_gui.interfaz_gui import obtener_ruta_base_datos, obtener_balance_diario
        ruta_db = obtener_ruta_base_datos()
        
        conexion = sqlite3.connect(ruta_db)
        cursor = conexion.cursor()
        
        # Consultar solo los tickets generados HOY
        sql_ventas_hoy = "SELECT id, creado_en FROM ventas WHERE date(creado_en) = date('now')"
        cursor.execute(sql_ventas_hoy)
        ventas_hoy = cursor.fetchall()
        
        if not ventas_hoy:
            conexion.close()
            return False, "No se registran transacciones operativas en el día actual para realizar el cierre."
            
        # 3. Construir la estructura exacta esperada por el VisorJSONGUI ("ventas_registradas")
        ventas_registradas = []
        
        sql_detalles = (
            "SELECT p.nombre, d.cantidad, d.precio_unitario, d.costo_unitario_historico "
            "FROM detalles_ventas d "
            "JOIN productos p ON d.producto_id = p.id "
            "WHERE d.venta_id = ?"
        )
        
        for venta in ventas_hoy:
            id_venta = venta[0]
            fecha_venta = venta[1]
            
            # Consultar los productos específicos de esta venta
            cursor.execute(sql_detalles, (id_venta,))
            detalles = cursor.fetchall()
            
            items_lista = []
            for det in detalles:
                nombre_prod = det[0]
                cant = int(det[1])
                p_unit = float(det[2])
                c_hist = float(det[3])
                subtotal = cant * p_unit
                
                items_lista.append({
                    "producto": nombre_prod,
                    "cantidad": cant,
                    "precio_unitario": p_unit,
                    "costo_adquisicion_historico": c_hist,
                    "subtotal_linea": subtotal
                })
                
            # Agregar el ticket completo a la lista maestra
            ventas_registradas.append({
                "ticket_id": id_venta,
                "fecha_hora_utc": fecha_venta,
                "items": items_lista
            })
            
        conexion.close()
        
        # 4. Obtener KPIs globales para los metadatos del reporte
        monto_ventas, retorno_costo, beneficio_neto = obtener_balance_diario()

        fecha_hoy_str = datetime.now().strftime("%Y-%m-%d")
        timestamp_completo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        
        # Ensamblar JSON combinando metadatos contables y el array de ventas compatible
        informe_estructurado = {
            "meta_datos": {
                "tipo_informe": "CIERRE_DIARIO_CAJA",
                "fecha_operación": fecha_hoy_str,
                "generado_en": timestamp_completo,
                "version_motor": "2.0.6"
            },
            "resumen_financiero": {
                "total_ventas_ingreso": float(monto_ventas),
                "total_retorno_costo": float(retorno_costo),
                "beneficio_neto_real": float(beneficio_neto),
                "cantidad_transacciones": len(ventas_hoy)
            },
            "ventas_registradas": ventas_registradas
        }

        # 5. Escribir archivo físico
        nombre_archivo = "cierre_diario_{0}.json".format(fecha_hoy_str)
        ruta_final_json = os.path.join(carpeta_diaria, nombre_archivo)

        with open(ruta_final_json, "w", encoding="utf-8") as archivo_json:
            json.dump(informe_estructurado, archivo_json, indent=4, ensure_ascii=False)

        return True, "Cierre ejecutado con éxito.\nInforme exportado en: informes/info_diario/{0}".format(nombre_archivo)

    except Exception as e:
        return False, "Fallo crítico en el proceso de empaquetado del informe: {0}".format(e)