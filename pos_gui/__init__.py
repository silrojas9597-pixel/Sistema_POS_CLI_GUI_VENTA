"""
Paquete: pos_gui
Descripción: Inicializador oficial del ecosistema gráfico del POS. 
             Configura la escala geométrica de alta densidad (DPI) y expone
             la interfaz pública del paquete de manera desacoplada.
Licencia: MIT
"""

# Regla 2: Blindaje total con bloques try-except para evitar colapsos al importar
try:
    import ctypes
    import os
    
    # Intentar activar la conciencia DPI nativa en sistemas Windows para evitar fuentes borrosas
    if os.name == 'nt':
        try:
            # Llamada a las APIs de sombreado y renderizado del núcleo del sistema operativo
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            # Contingencia secundaria si la versión de Windows es antigua
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass
except Exception as e:
    # Captura silenciosa defensiva: si el sistema no soporta las llamadas, el software continúa en pie
    print("[GUI-INIT-WARN] No se pudo establecer la optimización de alta definición DPI. Detalle: {0}".format(e))


def lanzar_entorno_grafico():
    """
    Punto de entrada unificado y optimizado de tipo Fachada (Facade).
    Implementa Lazy Loading para retrasar la carga de Tkinter en memoria
    hasta el instante exacto de su ejecución real.
    """
    try:
        # Regla 1: Importación perezosa bajo demanda local
        from pos_gui.menu_gui import lanzar_entorno_grafico as arrancar_maestro
        
        # Ejecutar el bucle maestro de la interfaz gráfica
        arrancar_maestro()
        
    except ImportError as e:
        print("[GUI-INIT-ERROR] Error de infraestructura modular. No se encontró 'menu_gui': {0}".format(e))
    except Exception as e:
        print("[GUI-INIT-CRITICAL] Fallo anómalo al invocar la subcapa gráfica: {0}".format(e))