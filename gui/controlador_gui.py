"""
Módulo: gui/controlador_gui.py
Descripción: Cerebro de control e intermediario lógico de la interfaz gráfica (GUI).
             Gestiona los eventos visuales, sanitiza entradas y enlaza de forma
             segura y desacoplada las vistas con el motor de persistencia en src/.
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

# Configuración del entorno de importación dinámico para evitar colisiones de rutas
directorio_actual = os.path.dirname(os.path.abspath(__file__))
directorio_raiz = os.path.dirname(directorio_actual)
if directorio_raiz not in sys.path:
    sys.path.insert(0, directorio_raiz)

def controlar_inicializacion_sistema(ruta_db, ruta_sql):
    """
    Orquesta la verificación e inicialización segura de las estructuras de datos.
    No utiliza retornos booleanos; devuelve códigos de estado descriptivos.
    """
    try:
        from src.crear_tabla import crear_tablas  # Regla 1: Lazy Loading Estricto
        
        resultado_motor = crear_tablas(ruta_db, ruta_sql)
        if resultado_motor:
            return "INICIALIZACION_COMPLETADA_CON_EXITO"
        return "FALLO_ESTRUCTURAL_EN_MOTOR_SQL"
    except Exception as e:
        print("Anomalía interceptada en el controlador de inicialización: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_INICIALIZACION"

def controlar_registro_producto(ruta_db, nombre, detalle, precio_adq, precio_vta, stock):
    """
    Recibe, valida defensivamente y procesa la inserción de un nuevo ítem.
    """
    try:
        # Sanitización primaria de cadenas de texto
        nombre_limpio = str(nombre).strip() if nombre else ""
        detalle_limpio = str(detalle).strip() if detalle else ""
        
        if not nombre_limpio:
            return "ERROR_CAMPO_NOMBRE_VACIO"
            
        # Validación de tipos de datos numéricos previa al procesamiento del backend
        try:
            val_precio_adq = float(precio_adq)
            val_precio_vta = float(precio_vta)
            val_stock = int(stock)
        except (ValueError, TypeError):
            return "ERROR_FORMATO_NUMERICO_INVALIDO"
            
        if val_precio_adq < 0.0 or val_precio_vta < 0.0 or val_stock < 0:
            return "ERROR_VALORES_NEGATIVOS_PROHIBIDOS"

        from src.cargar_tabla import registrar_producto  # Regla 1: Lazy Loading Estricto
        
        id_asignado = registrar_producto(
            db_path=ruta_db,
            nombre=nombre_limpio,
            detalle=detalle_limpio if detalle_limpio else None,
            precio_adquisicion=val_precio_adq,
            precio_venta=val_precio_vta,
            stock_disponible=val_stock
        )
        
        if id_asignado is not None:
            return "REGISTRO_PROCESADO_EXITOSAMENTE"
        return "OPERACION_RECHAZADA_POR_PERSISTENCIA"
        
    except Exception as e:
        print("Anomalía interceptada en el controlador de registro: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_REGISTRO"

def controlar_lectura_inventario(ruta_db):
    """
    Extrae de forma perezosa el inventario completo desde el motor de datos.
    Retorna el generador puro o un código de error de infraestructura.
    """
    try:
        if not os.path.exists(ruta_db):
            return "ERROR_REPOSITORIO_DATOS_INEXISTENTE"
            
        from src.leer_tabla import obtener_productos_lazy  # Regla 1: Lazy Loading Estricto
        return obtener_productos_lazy(ruta_db)
        
    except Exception as e:
        print("Anomalía interceptada en el controlador de consultas: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_LECTURA"

def controlar_actualizacion_producto(ruta_db, producto_id, nombre, detalle, precio_adq, precio_vta, stock):
    """
    Valida y procesa la modificación selectiva de filas de datos existentes.
    """
    try:
        # Validación obligatoria de la clave primaria
        try:
            val_id = int(producto_id)
        except (ValueError, TypeError):
            return "ERROR_ID_PRODUCCTO_INVALIDO"
            
        if val_id <= 0:
            return "ERROR_ID_DEB_SER_POSITIVO"

        # Formateo y tipado seguro de opcionales (cadenas vacías se interpretan como None)
        nombre_val = str(nombre).strip() if nombre and str(nombre).strip() else None
        detalle_val = str(detalle).strip() if detalle and str(detalle).strip() else None
        
        try:
            adq_val = float(precio_adq) if precio_adq is not None and str(precio_adq).strip() != "" else None
            vta_val = float(precio_vta) if precio_vta is not None and str(precio_vta).strip() != "" else None
            stk_val = int(stock) if stock is not None and str(stock).strip() != "" else None
        except (ValueError, TypeError):
            return "ERROR_FORMATO_DATOS_EDICION"

        # Validación defensiva contra valores negativos en modificaciones parciales
        if (adq_val is not None and adq_val < 0.0) or \
           (vta_val is not None and vta_val < 0.0) or \
           (stk_val is not None and stk_val < 0):
            return "ERROR_MODIFICACION_VALORES_NEGATIVOS"

        from src.editar_tabla import actualizar_producto  # Regla 1: Lazy Loading Estricto
        
        exito_edicion = actualizar_producto(
            db_path=ruta_db,
            producto_id=val_id,
            nombre=nombre_val,
            detalle=detalle_val,
            precio_adquisicion=adq_val,
            precio_venta=vta_val,
            stock_disponible=stk_val
        )
        
        if exito_edicion:
            return "EDICION_PROCESADA_EXITOSAMENTE"
        return "REGISTRO_NO_ENCONTRADO_O_SIN_CAMBIOS"
        
    except Exception as e:
        print("Anomalía interceptada en el controlador de edición: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_EDICION"

def controlar_eliminacion_individual(ruta_db, producto_id):
    """
    Ejecuta la remoción física/lógica de un producto filtrado por su ID.
    """
    try:
        try:
            val_id = int(producto_id)
        except (ValueError, TypeError):
            return "ERROR_ID_ELIMINACION_INVALIDO"

        from src.eliminar_tabla import eliminar_producto  # Regla 1: Lazy Loading Estricto
        
        exito_borrado = eliminar_producto(ruta_db, val_id)
        if exito_borrado:
            return "ELIMINACION_EJECUTADA_CON_EXITO"
        return "ID_INEXISTENTE_OPERACION_RECHAZADA"
        
    except Exception as e:
        print("Anomalía interceptada en el controlador de bajas: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_BAJA"

def controlar_purga_total_tablas(ruta_db):
    """
    Ejecuta de forma irreversible la destrucción completa de la tabla de inventario.
    """
    try:
        from src.eliminar_tabla import eliminar_tabla_productos  # Regla 1: Lazy Loading Estricto
        
        eliminar_tabla_productos(ruta_db)
        return "PURGA_TOTAL_INVENTARIO_EXITOSA"
        
    except Exception as e:
        print("Anomalía destructiva interceptada en el controlador de purgas: {0}".format(e))
        return "ERROR_CRITICO_DURANTE_PURGA"