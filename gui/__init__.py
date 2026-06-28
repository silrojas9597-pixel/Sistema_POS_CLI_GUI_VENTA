"""
Módulo: gui/__init__.py
Descripción: Inicializador oficial del paquete de interfaz gráfica (GUI).
             Expone la API pública implementando un diseño de Lazy Loading radical
             para evitar el consumo prematuro de recursos en el hilo principal.
Licencia: MIT
"""

import os

def limpiar_consola_sistema():
    """
    Purga los flujos de la terminal de comandos según el sistema operativo.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Regla 7: Ejecución mandatoria de limpieza al inicializar el paquete en memoria
limpiar_consola_sistema()

def lanzar_interfaz_grafica(ruta_db, ruta_sql):
    """
    Puente de enrutamiento perezoso (Lazy Loading). Importa y despliega la
    ventana raíz de producción únicamente bajo demanda explícita.
    """
    try:
        # Regla 1: Lazy Loading absoluto a nivel de paquete de software
        from gui.interfaz_principal import lanzar_interfaz_grafica as lanzar_real
        
        return lanzar_real(ruta_db, ruta_sql)
    except Exception as e:
        print("Anomalía interceptada en el puente de inicialización GUI: {0}".format(e))
        return "ERROR_FASE_ACOPLAMIENTO"