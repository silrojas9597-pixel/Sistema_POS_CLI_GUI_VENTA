"""
Módulo: modulo_caja.py (Dentro de pos_gui/)
Descripción: Panel visual de control financiero y arqueo diario (Registro de Caja).
             Muestra de forma limpia las métricas de venta total, retorno de costo
             y beneficio neto (ganancias) del día en curso.
Licencia: MIT
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from pos_gui.estilos import COLOR_FONDO_INPUT

class PanelCajaGUI(tk.Frame):
    """
    Componente modular autónomo que se acopla en el contenedor central.
    Diseñado bajo arquitectura limpia para aislar la vista de la persistencia.
    """
    def __init__(self, contenedor_padre):
        try:
            # Cargar constantes estéticas centralizadas de forma fresca
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            
            # Inicializador de la clase base Frame de tkinter
            tk.Frame.__init__(self, contenedor_padre, bg=COLOR_FONDO_PRINCIPAL)
            
            # Construcción de la arquitectura visual interna
            self._inicializar_componentes_visuales()
            
            # Cargar y calcular los balances contables en el instante de apertura
            self.actualizar_datos_caja()
            
        except Exception as e:
            print("[GUI-ERROR] Fallo crítico al instanciar el Panel de Caja Diario: {0}".format(e))

    def _inicializar_componentes_visuales(self):
        """
        Estructura la geometría del panel utilizando contenedores de diseño (tarjetas)
        con alta visibilidad de acuerdo con la paleta de estilos corporativa.
        """
        from pos_gui.estilos import (
            COLOR_FONDO_PANEL, COLOR_TEXTO_BLANCO, COLOR_TEXTO_MUTADO,
            COLOR_PRIMARIO, FUENTE_TITULO, FUENTE_SUB_TITULO, FUENTE_DIGITAL,
            COLOR_BORDES
        )
        
        # 1. ENCABEZADO DE LA SECCIÓN
        frame_cabecera = tk.Frame(self, bg=self["bg"])
        frame_cabecera.pack(fill=tk.X, padx=25, pady=(20, 10))
        
        lbl_titulo = tk.Label(
            frame_cabecera, 
            text="3. REGISTRO DIARIO DE CAJA", 
            font=FUENTE_TITULO, 
            fg=COLOR_TEXTO_BLANCO, 
            bg=self["bg"]
        )
        lbl_titulo.pack(side=tk.LEFT)
        
        lbl_sub_titulo = tk.Label(
            frame_cabecera, 
            text=" Balance contable operacional del día de la fecha", 
            font=("Segoe UI", 10, "italic"), 
            fg=COLOR_TEXTO_MUTADO, 
            bg=self["bg"]
        )
        lbl_sub_titulo.pack(side=tk.LEFT, padx=10, pady=5)

        # Botón de Refrescar manual integrado en la cabecera para mayor dinamismo
        btn_refrescar = tk.Button(
            frame_cabecera,
            text="Actualizar Balance",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_FONDO_PANEL,
            fg=COLOR_PRIMARIO,
            bd=1,
            relief=tk.SOLID,
            highlightbackground=COLOR_BORDES,
            cursor="hand2",
            command=self.actualizar_datos_caja,
            padx=15,
            pady=3
        )
        btn_refrescar.pack(side=tk.RIGHT)

        # Separador visual horizontal
        div_horizontal = tk.Frame(self, height=1, bg=COLOR_BORDES)
        div_horizontal.pack(fill=tk.X, padx=25, pady=5)

        # 2. CONTENEDOR CENTRAL DE KPIS FINANCIEROS (Estilo Tarjeta Unificada)
        self.tarjeta_balance = tk.Frame(
            self, 
            bg=COLOR_FONDO_PANEL, 
            bd=1, 
            relief=tk.SOLID, 
            highlightbackground=COLOR_BORDES
        )
        self.tarjeta_balance.pack(fill=tk.X, padx=25, pady=15)

        # Bloque A: Venta Total (Monto Bruto Facturado)
        frame_ventas = tk.Frame(self.tarjeta_balance, bg=COLOR_FONDO_PANEL)
        frame_ventas.pack(fill=tk.X, padx=30, pady=(25, 10))
        
        lbl_tit_ventas = tk.Label(
            frame_ventas, 
            text="TOTAL DE VENTAS (INGRESOS)", 
            font=FUENTE_SUB_TITULO, 
            fg=COLOR_TEXTO_BLANCO, 
            bg=COLOR_FONDO_PANEL
        )
        lbl_tit_ventas.pack(anchor=tk.W)
        
        self.lbl_val_ventas = tk.Label(
            frame_ventas, 
            text="Gs. 0", 
            font=FUENTE_DIGITAL, 
            fg=COLOR_TEXTO_BLANCO, 
            bg=COLOR_FONDO_PANEL
        )
        self.lbl_val_ventas.pack(anchor=tk.W, pady=2)

        # Bloque B: Retorno del Costo (Inversión Recuperada de Mercaderías)
        frame_costos = tk.Frame(self.tarjeta_balance, bg=COLOR_FONDO_PANEL)
        frame_costos.pack(fill=tk.X, padx=30, pady=10)
        
        lbl_tit_costos = tk.Label(
            frame_costos, 
            text="TOTAL RETORNO DE COSTO (INVERSIÓN EN MERCADERÍA)", 
            font=FUENTE_SUB_TITULO, 
            fg=COLOR_TEXTO_MUTADO, 
            bg=COLOR_FONDO_PANEL
        )
        lbl_tit_costos.pack(anchor=tk.W)
        
        self.lbl_val_costos = tk.Label(
            frame_costos, 
            text="Gs. 0", 
            font=("Consolas", 20, "bold"), 
            fg=COLOR_TEXTO_MUTADO, 
            bg=COLOR_FONDO_PANEL
        )
        self.lbl_val_costos.pack(anchor=tk.W, pady=2)

        # Línea divisoria interna de la tarjeta
        div_interna = tk.Frame(self.tarjeta_balance, height=1, bg=COLOR_BORDES)
        div_interna.pack(fill=tk.X, padx=30, pady=15)

        # Bloque C: Beneficio Neto (Ganancia Real Limpia)
        frame_ganancia = tk.Frame(self.tarjeta_balance, bg=COLOR_FONDO_PANEL)
        frame_ganancia.pack(fill=tk.X, padx=30, pady=(10, 25))
        
        lbl_tit_ganancia = tk.Label(
            frame_ganancia, 
            text="TOTAL DE LA GANANCIA (BENEFICIO NETO REAL)", 
            font=FUENTE_SUB_TITULO, 
            fg=COLOR_PRIMARIO, 
            bg=COLOR_FONDO_PANEL
        )
        lbl_tit_ganancia.pack(anchor=tk.W)
        
        self.lbl_val_ganancia = tk.Label(
            frame_ganancia, 
            text="Gs. 0", 
            font=FUENTE_DIGITAL, 
            fg=COLOR_PRIMARIO, 
            bg=COLOR_FONDO_PANEL
        )
        self.lbl_val_ganancia.pack(anchor=tk.W, pady=2)

        # =====================================================================
        # CONTENEDOR DE ACCIONES DE CONTROL (Cierre de Caja Diario)
        # =====================================================================
        # Recuperamos el color de fondo real del panel para mantener consistencia
        fondo_real = self["bg"]
        
        frame_acciones = tk.Frame(self, bg=fondo_real)
        frame_acciones.pack(fill=tk.X, padx=30, pady=20)
        
        # Botón industrial para ejecutar el cierre y exportar el JSON
        self.btn_cerrar_caja = tk.Button(
            frame_acciones,
            text="Cerrar Caja y Exportar .JSON Diario",
            font=FUENTE_SUB_TITULO,
            bg=COLOR_FONDO_INPUT,
            fg=COLOR_PRIMARIO,
            activebackground=COLOR_PRIMARIO,
            activeforeground=COLOR_TEXTO_BLANCO,
            bd=1,
            relief=tk.SOLID,
            cursor="hand2",
            padx=15,
            pady=10,
            command=self._accion_ejecutar_cierre
        )
        self.btn_cerrar_caja.pack(anchor=tk.W)

    def actualizar_datos_caja(self):
        """
        Invoca de forma perezosa y segura al puente de datos para extraer los
        cálculos de la base de datos y actualizar la pantalla en tiempo real.
        """
        try:
            # Regla 1: Lazy Loading Estricto hacia el traductor de datos GUI
            from pos_gui.interfaz_gui import obtener_balance_diario
            
            # Ejecutar la extracción atómica desde SQLite
            monto_ventas, retorno_costo, beneficio_neto = obtener_balance_diario()
            
            # Plantilla estandarizada de renderizado monetario (Guananíes sin decimales)
            plantilla_dinero = "Gs. {0:,.0f}"
            
            # Inyección de los datos procesados en los controles de pantalla
            self.lbl_val_ventas.configure(text=plantilla_dinero.format(monto_ventas))
            self.lbl_val_costos.configure(text=plantilla_dinero.format(retorno_costo))
            self.lbl_val_ganancia.configure(text=plantilla_dinero.format(beneficio_neto))
            
        except Exception as e:
            print("[GUI-ERROR] Anomalía al refrescar los componentes analíticos de caja: {0}".format(e))

    def _accion_ejecutar_cierre(self):
        """
        Manejador de eventos que solicita confirmación al operador antes de
        sellar la caja diaria y generar el archivo físico JSON.
        """
        confirmacion = messagebox.askyesno(
            "Confirmación de Auditoría",
            "¿Está seguro de que desea proceder con el cierre de la caja actual?\nEsto consolidará los reportes diarios."
        )
        
        if not confirmacion:
            return

        try:
            # Importación perezosa estricta hacia el puente de datos
            from pos_gui.interfaz_gui import ejecutar_cierre_caja_diario
            
            # Ejecutar operación defensiva
            exito, mensaje = ejecutar_cierre_caja_diario()
            
            if exito:
                messagebox.showinfo("Cierre Exitoso", mensaje)
                self.actualizar_datos_caja()
            else:
                messagebox.showwarning("Atención", mensaje)
                
        except Exception as e:
            print("[GUI-ERROR] Fallo al despachar la acción de cierre de caja: {0}".format(e))
            messagebox.showerror("Anomalía Crítica", "No se pudo completar el volcado de datos.")