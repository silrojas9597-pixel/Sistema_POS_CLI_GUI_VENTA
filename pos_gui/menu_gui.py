"""
Módulo: menu_gui.py (Dentro de pos_gui/)
Descripción: Orquestador y contenedor maestro de la Interfaz Gráfica de Usuario (GUI).
             Gestiona la ventana principal, marcos de navegación lateral y el
             intercambio dinámico de paneles mediante Lazy Loading.
Licencia: MIT
"""

import os
import sys
import tkinter as tk
from tkinter import messagebox

# Regla 7: Limpieza absoluta de la consola de comandos al instanciarse el módulo
os.system('cls' if os.name == 'nt' else 'clear')

class MenuPrincipalGUI:
    """
    Clase Maestra que gobierna el ciclo de vida de la ventana raíz (Tk)
    y la distribución geométrica de los contenedores visuales.
    """
    def __init__(self):
        try:
            # Inicialización de la ventana raíz de Tkinter
            self.raiz = tk.Tk()
            self.raiz.title("SISTEMA CENTRAL POS - ENTORNO GRÁFICO v2.0.6")
            
            # Forzar la remoción del módulo del registro para asegurar lectura fresca del disco
            if "pos_gui.estilos" in sys.modules:
                del sys.modules["pos_gui.estilos"]
            if "estilos" in sys.modules:
                del sys.modules["estilos"]
                
            # Cargar configuraciones estéticas de forma controlada y fresca desde el disco
            from pos_gui.estilos import (
                VENTANA_ANCHO, VENTANA_ALTO, COLOR_FONDO_PRINCIPAL, 
                COLOR_FONDO_PANEL, COLOR_TEXTO_BLANCO, COLOR_BORDES
            )
            
            # Configurar geometría de la ventana maestra
            self.raiz.geometry("{0}x{1}".format(VENTANA_ANCHO, VENTANA_ALTO))
            self.raiz.configure(bg=COLOR_FONDO_PRINCIPAL)
            self.raiz.resizable(False, False)
            
            # Elemento para rastrear el panel actualmente desplegado en el contenedor central
            self.panel_activo = None
            
            # 1. CONSTRUCCIÓN DEL MARCO LATERAL DE NAVEGACIÓN
            frame_lateral = tk.Frame(
                self.raiz, 
                bg=COLOR_FONDO_PANEL, 
                width=250, 
                bd=0
            )
            frame_lateral.pack(side=tk.LEFT, fill=tk.Y)
            frame_lateral.pack_propagate(False)
            
            # Título de cabecera de la barra lateral
            lbl_seccion = tk.Label(
                frame_lateral,
                text="NAVEGACIÓN POS",
                font=("Segoe UI", 11, "bold"),
                bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO,
                pady=20
            )
            lbl_seccion.pack(fill=tk.X)
            
            # Separador visual de menú
            div_menu = tk.Frame(frame_lateral, height=1, bg=COLOR_BORDES)
            div_menu.pack(fill=tk.X, padx=10, pady=5)
            
            # BOTÓN 1: Ventas / Terminal de Facturación de Caja
            btn_ventas = tk.Button(
                frame_lateral,
                text="1. CAJA POS (VENTAS)",
                font=("Segoe UI", 10, "bold"),
                bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO,
                bd=0,
                anchor=tk.W,
                padx=20,
                pady=12,
                cursor="hand2",
                relief=tk.FLAT,
                command=self._accion_navegar_ventas
            )
            btn_ventas.pack(fill=tk.X, pady=2)
            
            # BOTÓN 2: Historial de Auditoría de Tickets
            btn_historial = tk.Button(
                frame_lateral,
                text="2. HISTORIAL DE VENTAS",
                font=("Segoe UI", 10, "bold"),
                bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO,
                bd=0,
                anchor=tk.W,
                padx=20,
                pady=12,
                cursor="hand2",
                relief=tk.FLAT,
                command=self._accion_navegar_historial
            )
            btn_historial.pack(fill=tk.X, pady=2)
            
            # BOTÓN 3: Registro Diario y Balance de Caja (Incorporación Nueva)
            btn_caja = tk.Button(
                frame_lateral,
                text="3. BALANCE DE CAJA",
                font=("Segoe UI", 10, "bold"),
                bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO,
                bd=0,
                anchor=tk.W,
                padx=20,
                pady=12,
                cursor="hand2",
                relief=tk.FLAT,
                command=self._accion_navegar_caja
            )
            btn_caja.pack(fill=tk.X, pady=2)

            # BOTÓN 4: Registro De Mercaderias, STOCK
            btn_caja = tk.Button(
                frame_lateral,
                text="4. REGISTRO MERCADERIAS",
                font=("Segoe UI", 10, "bold"),
                bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO,
                bd=0,
                anchor=tk.W,
                padx=20,
                pady=12,
                cursor="hand2",
                relief=tk.FLAT,
                command=self._lanzar_registro_independiente
            )
            btn_caja.pack(fill=tk.X, pady=2)
            
            # 2. CONSTRUCCIÓN DEL CONTENEDOR CENTRAL DINÁMICO
            self.contenedor_principal = tk.Frame(
                self.raiz, 
                bg=COLOR_FONDO_PRINCIPAL
            )
            self.contenedor_principal.pack(side=tk.RIGHT, fill=tk.BOTH, expand=tk.YES)
            
            # Montar por defecto la pantalla operativa de facturación al iniciar
            self._accion_navegar_ventas()
            
        except Exception as e:
            print("[GUI-MASTER-ERROR] Error al inicializar el menú maestro: {0}".format(e))
            
    def arrancar_bucle_maestro(self):
        """Ejecuta de forma controlada el loop principal de Tkinter."""
        try:
            self.raiz.mainloop()
        except Exception as e:
            print("[GUI-CRITICAL] Fallo en el bucle principal de Tkinter: {0}".format(e))
            
    def _accion_navegar_ventas(self):
        """Navega de forma perezosa al panel visual de la terminal de facturación."""
        try:
            if self.panel_activo:
                self.panel_activo.destroy()
            from pos_gui.modulo_ventas import PanelVentasGUI
            self.panel_activo = PanelVentasGUI(self.contenedor_principal)
            self.panel_activo.pack(fill=tk.BOTH, expand=tk.YES)
        except Exception as e:
            print("[GUI-NAV-ERROR] Error de enrutamiento hacia Ventas: {0}".format(e))
            
    def _accion_navegar_historial(self):
        """Navega de forma perezosa al panel de auditoría e historial de tickets."""
        try:
            if self.panel_activo:
                self.panel_activo.destroy()
            from pos_gui.modulo_historial import PanelHistorialGUI
            self.panel_activo = PanelHistorialGUI(self.contenedor_principal)
            self.panel_activo.pack(fill=tk.BOTH, expand=tk.YES)
        except Exception as e:
            print("[GUI-NAV-ERROR] Error de enrutamiento hacia Historial: {0}".format(e))

    def _accion_navegar_caja(self):
        """
        Controlador de navegación que destruye el panel activo actual e instancia
        el Panel de Caja Diario de forma totalmente perezosa (Lazy Loading).
        """
        try:
            # 1. Limpieza del área de visualización central activa
            if self.panel_activo:
                self.panel_activo.destroy()
                
            # 2. Importación perezosa local justo en el instante del evento click
            from pos_gui.modulo_caja import PanelCajaGUI
            
            # 3. Construcción del componente sobre el contenedor maestro
            self.panel_activo = PanelCajaGUI(self.contenedor_principal)
            self.panel_activo.pack(fill=tk.BOTH, expand=tk.YES)
            
        except ImportError as err_infra:
            messagebox.showerror(
                "Fallo de Infraestructura",
                "No se pudo inicializar el módulo financiero de caja. Detalle: {0}".format(err_infra)
            )
        except Exception as e:
            print("[GUI-NAV-ERROR] Anomalía al permutar al panel de caja diario: {0}".format(e))

    def _lanzar_registro_independiente(self):
        """
        Lanza el sistema de registro de mercaderías (gui/interfaz_principal.py)
        como un proceso hijo del sistema operativo, garantizando aislamiento 
        total del POS principal.
        """
        try:
            import subprocess
            import sys
            import os

            # 1. Calcular la ruta absoluta al script de destino
            # Estamos en 'pos_gui/', necesitamos subir un nivel y entrar en 'gui/'
            directorio_actual = os.path.dirname(os.path.abspath(__file__))
            directorio_raiz = os.path.dirname(directorio_actual)
            ruta_script_mercaderias = os.path.join(directorio_raiz, "gui", "interfaz_principal.py")

            # 2. Validar existencia del archivo antes de disparar
            if not os.path.exists(ruta_script_mercaderias):
                raise FileNotFoundError("No se encontró el módulo 'gui/interfaz_principal.py'.")

            # 3. Lanzar proceso independiente (No bloqueante)
            # sys.executable asegura que usemos el mismo entorno de Python (venv)
            subprocess.Popen([sys.executable, ruta_script_mercaderias])
            
        except Exception as e:
            # Captura defensiva para no colapsar el POS si falla el lanzamiento
            print("[LAB-ERROR] Fricción al invocar sistema independiente: {0}".format(e))
            messagebox.showerror(
                "Error de Sistema", 
                "No se pudo iniciar el Registro de Mercaderías. Contacte al administrador del sistema."
            )

def lanzar_entorno_grafico():
    """
    Función de entrada limpia diseñada para ser invocada perezosamente.
    """
    try:
        app = MenuPrincipalGUI()
        app.arrancar_bucle_maestro()
    except Exception as e:
        print("Imposible arrancar el subsistema visual: {0}".format(e))

# ==============================================================================
# BLOQUE DE EJECUCIÓN AUTÓNOMA E INDEPENDIENTE
# ==============================================================================
if __name__ == "__main__":
    try:
        # Resolver dinámicamente el directorio padre para las importaciones de 'pos_gui'
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_padre = os.path.dirname(directorio_actual)
        
        if directorio_padre not in sys.path:
            sys.path.insert(0, directorio_padre)
            
        # Forzar la purga absoluta del registro de módulos cargados para evitar lecturas viejas
        for modulo_viejo in ["pos_gui.estilos", "estilos"]:
            if modulo_viejo in sys.modules:
                del sys.modules[modulo_viejo]
                
        # Lanzar el entorno gráfico independiente con los datos en tiempo real
        lanzar_entorno_grafico()
        
    except Exception as error_arranque:
        print("Error fatal de arranque en el ecosistema gráfico: {0}".format(error_arranque))