"""
Módulo: modulo_historial.py (Dentro de pos_gui/)
Descripción: Panel visual de auditoría y balance financiero (Historial de Caja).
             Renderiza resúmenes de transacciones y desglosa los registros 
             históricos consumiendo el puente de forma perezosa y defensiva.
Licencia: MIT
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class PanelHistorialGUI(tk.Frame):
    """
    Componente modular que se acopla dinámicamente en el contenedor central.
    Mapea el estado analítico de los balances de caja y auditoría del POS.
    """
    def __init__(self, contenedor_padre):
        try:
            # Cargar constantes estéticas centralizadas
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            
            # Inicializador de la clase base Frame de tkinter
            tk.Frame.__init__(self, contenedor_padre, bg=COLOR_FONDO_PRINCIPAL)
            
            # Construcción de la interfaz analítica
            self._inicializar_componentes_visuales()
            
            # Cargar y refrescar los flujos de datos en el instante de apertura
            self.actualizar_datos_auditoria()
            
        except Exception as e:
            print("[GUI-ERROR] Fallo crítico al instanciar el Panel de Historial: {0}".format(e))

    def _inicializar_componentes_visuales(self):
        """
        Distribuye la pantalla de forma vertical: Tarjetas de resumen arriba, grilla abajo.
        """
        try:
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL, PAD_EXTERNO
            
            # 1. CONTENEDOR SUPERIOR: Tarjetas de Resumen Financiero (KPIs)
            self.panel_kpis = tk.Frame(self, bg=COLOR_FONDO_PRINCIPAL)
            self.panel_kpis.pack(side=tk.TOP, fill=tk.X, padx=PAD_EXTERNO, pady=(PAD_EXTERNO, 5))
            self._construir_tarjetas_kpi()
            
            # 2. CONTENEDOR CENTRAL/INFERIOR: Grilla Tabular de Auditoría Detallada
            self.panel_grilla = tk.Frame(self, bg=COLOR_FONDO_PRINCIPAL)
            self.panel_grilla.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, padx=PAD_EXTERNO, pady=PAD_EXTERNO)
            self._construir_tabla_historial()
            
        except Exception as e:
            print("[GUI-ERROR] Error en la distribución de la interfaz de historial: {0}".format(e))

    def _construir_tarjetas_kpi(self):
        """
        Pinta los bloques visuales de control rápido para ver totales acumulados de caja.
        """
        try:
            from pos_gui.estilos import (
                COLOR_FONDO_PANEL, COLOR_TEXTO_BLANCO, COLOR_TEXTO_MUTADO,
                COLOR_PRIMARIO, FUENTE_SUB_TITULO, FUENTE_TEXTO, FUENTE_TITULO
            )
            
            # --- TARJETA 1: TOTAL BRUTO ACUMULADO ---
            card_ventas = tk.Frame(self.panel_kpis, bg=COLOR_FONDO_PANEL, bd=1, relief=tk.FLAT)
            card_ventas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=5)
            
            lbl_v_tit = tk.Label(card_ventas, text="Total Facturado (Caja)", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_MUTADO, font=FUENTE_TEXTO)
            lbl_v_tit.pack(anchor="w", padx=15, pady=(10, 2))
            
            self.lbl_kpi_ventas = tk.Label(card_ventas, text="Gs. 0", bg=COLOR_FONDO_PANEL, fg=COLOR_PRIMARIO, font=FUENTE_TITULO)
            self.lbl_kpi_ventas.pack(anchor="w", padx=15, pady=(0, 10))
            
            # --- TARJETA 2: TRANSACCIONES PROCESADAS ---
            card_tickets = tk.Frame(self.panel_kpis, bg=COLOR_FONDO_PANEL, bd=1, relief=tk.FLAT)
            card_tickets.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)
            
            lbl_t_tit = tk.Label(card_tickets, text="Tickets Emitidos", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_MUTADO, font=FUENTE_TEXTO)
            lbl_t_tit.pack(anchor="w", padx=15, pady=(10, 2))
            
            self.lbl_kpi_tickets = tk.Label(card_tickets, text="0 Transacciones", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_BLANCO, font=FUENTE_TITULO)
            self.lbl_kpi_tickets.pack(anchor="w", padx=15, pady=(0, 10))
            
        except Exception as e:
            print("[GUI-ERROR] No se pudieron maquetar los paneles KPI: {0}".format(e))

    def _construir_tabla_historial(self):
        """
        Configura la estructura tabular para listar cronológicamente las ventas previas.
        E incluye el panel de acciones inferiores con acceso directo a la auditoría de reportes.
        """
        try:
            from pos_gui.estilos import FUENTE_TEXTO, COLOR_FONDO_PANEL, COLOR_TEXTO_BLANCO, COLOR_PRIMARIO
            
            # Etiqueta de sección
            lbl_seccion = tk.Label(self.panel_grilla, text="Registro Histórico de Auditoría:", bg="#121212", fg=COLOR_TEXTO_BLANCO, font=FUENTE_TEXTO)
            lbl_seccion.pack(anchor="w", pady=(0, 5))
            
            # Contenedor de la grilla
            frame_tabla = tk.Frame(self.panel_grilla, bg="#121212")
            frame_tabla.pack(fill=tk.BOTH, expand=True)
            
            columnas = ("id_venta", "fecha", "articulos", "total")
            self.tabla_historial = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
            
            # Definición de cabeceras tabulares
            self.tabla_historial.heading("id_venta", text="Nro. Ticket")
            self.tabla_historial.heading("fecha", text="Fecha y Hora")
            self.tabla_historial.heading("articulos", text="Cant. Ítems")
            self.tabla_historial.heading("total", text="Total Transacción")
            
            # Dimensionamiento de columnas
            self.tabla_historial.column("id_venta", width=100, anchor="center")
            self.tabla_historial.column("fecha", width=180, anchor="center")
            self.tabla_historial.column("articulos", width=110, anchor="center")
            self.tabla_historial.column("total", width=150, anchor="e")
            
            # Scrollbar vertical para navegación masiva
            scroll_v = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tabla_historial.yview)
            self.tabla_historial.configure(yscrollcommand=scroll_v.set)
            
            scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
            self.tabla_historial.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # --- PANEL DE ACCIONES INFERIORES ---
            # Sub-contenedor inferior para alinear múltiples botones de acción de forma simétrica
            frame_acciones = tk.Frame(self.panel_grilla, bg="#121212")
            frame_acciones.pack(fill=tk.X, pady=10)
            
            # NUEVO BOTÓN: Disparador independiente del módulo de informes JSON
            btn_auditoria = tk.Button(
                frame_acciones, text="📊 Ver Auditoría de Informes (JSON/PDF)", bg=COLOR_PRIMARIO,
                fg=COLOR_TEXTO_BLANCO, font=FUENTE_TEXTO, bd=0, padx=12, pady=6,
                cursor="hand2", command=self._accion_abrir_visor_informes
            )
            btn_auditoria.pack(side=tk.LEFT)
            
            # BOTÓN EXISTENTE REPOSICIONADO: Sincronizar Balance de Caja
            btn_refrescar = tk.Button(
                frame_acciones, text="🔄 Sincronizar Balance de Caja", bg=COLOR_FONDO_PANEL,
                fg=COLOR_TEXTO_BLANCO, font=FUENTE_TEXTO, bd=0, padx=12, pady=6,
                cursor="hand2", command=self.actualizar_datos_auditoria
            )
            btn_refrescar.pack(side=tk.RIGHT)
            
        except Exception as e:
            print("[GUI-ERROR] Fallo al armar la tabla del historial analítico: {0}".format(e))

    def actualizar_datos_auditoria(self):
        """
        Consulta al puente de la interfaz gráfica y reconstruye las filas
        de la tabla de auditoría actualizando los contadores globales KPI con datos reales.
        """
        try:
            # Limpieza defensiva de cualquier residuo previo en la grilla visual
            for elemento in self.tabla_historial.get_children():
                self.tabla_historial.delete(elemento)
                
            total_caja_acumulado = 0.0
            
            # Importación perezosa local para conectar el puente de datos real
            from pos_gui.interfaz_gui import consultar_historial_ventas
            
            # Consumir el túnel de persistencia SQLite de manera legítima
            registros_historicos = consultar_historial_ventas()
            
            conteo_tickets = len(registros_historicos)
            
            # Inyección de filas reales en las celdas de la grilla interactiva
            for fila in registros_historicos:
                # Estructura devuelta por la consulta: ID, Fecha, Cantidad_Articulos, Monto_Total
                id_v, fecha_v, cant_v, monto_v = fila
                
                # Manejo seguro si la venta se creó vacía por anomalía externa
                cantidad_real = int(cant_v) if cant_v else 0
                monto_float = float(monto_v) if monto_v else 0.0
                
                self.tabla_historial.insert("", tk.END, values=(
                    id_v,
                    fecha_v,
                    cantidad_real,
                    "Gs. {0:,.0f}".format(monto_float)
                ))
                total_caja_acumulado += monto_float
            
            # --- ACTUALIZACIÓN REDUNDANTE DE CONTROLES DE PANTALLA ---
            plantilla_dinero = "Gs. {0:,.0f}"
            plantilla_tickets = "{0} Transacciones"
            
            self.lbl_kpi_ventas.configure(text=plantilla_dinero.format(total_caja_acumulado))
            self.lbl_kpi_tickets.configure(text=plantilla_tickets.format(conteo_tickets))
            
        except Exception as e:
            plantilla_err = "No se pudo refrescar el panel de auditoría: {0}"
            messagebox.showerror("Error de Carga", plantilla_err.format(e))
    
    def _accion_abrir_visor_informes(self):
        """
        Invoca de forma perezosa e independiente el módulo de Informes JSON.
        Levanta una ventana flotante (Toplevel) sin bloquear la terminal principal.
        """
        try:
            # Regla 1: Lazy Loading estricto para no penalizar el arranque del sistema
            from pos_gui.modulo_informes import SelectorInformesGUI
            
            # Al instanciar, la clase automáticamente genera su propia ventana tk.Toplevel()
            SelectorInformesGUI()
            
        except ImportError as e:
            messagebox.showerror(
                "Error de Infraestructura", 
                "No se pudo localizar el módulo de reportes. Detalle: {0}".format(e)
            )
        except Exception as e:
            messagebox.showerror(
                "Anomalía de Interfaz", 
                "Fallo crítico al invocar el visor de auditoría: {0}".format(e)
            )