"""
Módulo: modulo_informes.py
Descripción: Subsistema independiente de visualización de reportes JSON.
             Flujo: Selector de Categoría -> Selector de Archivo -> Visor JSON.
"""

import os
import sys

def obtener_controlador_tkinter():
    import tkinter as tk
    return tk

class VisorJSONGUI:
    """
    Visor de reportes de grado industrial con capacidad de exportación PDF.
    """
    def __init__(self, titulo_reporte, datos_json):
        try:
            import tkinter as tk
            from tkinter import ttk
            
            self.datos = datos_json # Guardamos referencia para exportar
            self.titulo = titulo_reporte
            
            self.ventana = tk.Toplevel()
            self.ventana.title("INFORME DE AUDITORÍA: {0}".format(titulo_reporte.upper()))
            self.ventana.geometry("1100x750")
            
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            self.ventana.configure(bg=COLOR_FONDO_PRINCIPAL)
            
            # Construcción de componentes
            self._construir_menu()
            self._construir_grilla_profesional(datos_json)
            self._construir_footer_financiero(datos_json)
            
        except Exception as e:
            print("[GUI-ERROR] Fallo al inicializar el visor profesional: {0}".format(e))

    def _construir_menu(self):
        import tkinter as tk
        from tkinter import messagebox, filedialog
        
        menu_bar = tk.Menu(self.ventana)
        menu_archivo = tk.Menu(menu_bar, tearoff=0)
        
        # Opción exportar
        menu_archivo.add_command(label="Exportar a PDF", command=self._exportar_a_pdf)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Cerrar", command=self.ventana.destroy)
        
        menu_bar.add_cascade(label="Archivo", menu=menu_archivo)
        self.ventana.config(menu=menu_bar)

    def _exportar_a_pdf(self):
        """
        Versión blindada: Sanitiza los datos antes de exportar para evitar corrupción.
        """
        import tkinter as tk
        from tkinter import filedialog, messagebox
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        
        # Función auxiliar para limpiar texto y evitar errores de codificación
        def limpiar(texto):
            if texto is None: return ""
            return str(texto).encode('ascii', 'ignore').decode('ascii')

        ruta = filedialog.asksaveasfilename(
            title="Guardar Reporte", defaultextension=".pdf", 
            filetypes=[("PDF", "*.pdf")], initialfile="Reporte_Auditoria.pdf"
        )
        if not ruta: return

        try:
            doc = SimpleDocTemplate(ruta, pagesize=A4)
            elementos = []
            estilos = getSampleStyleSheet()
            
            elementos.append(Paragraph("REPORTE DE AUDITORÍA: " + limpiar(self.titulo), estilos['Title']))
            elementos.append(Spacer(1, 12))
            
            # Datos de la tabla
            data = [["TICKET ID", "FECHA", "PRODUCTO", "CANT", "P. UNIT", "COSTO", "TOTAL"]]
            
            total_ventas = 0.0
            total_costos = 0.0
            
            for venta in self.datos.get("ventas_registradas", []):
                for item in venta.get("items", []):
                    precio = item.get("precio_unitario", 0)
                    costo = item.get("costo_adquisicion_historico", 0)
                    subtotal = item.get("subtotal_linea", 0)
                    
                    total_ventas += subtotal
                    total_costos += (costo * item.get("cantidad", 0))
                    
                    # Usamos la función limpiar() para evitar caracteres que corrompan el PDF
                    data.append([
                        limpiar(venta.get("ticket_id")),
                        limpiar(venta.get("fecha_hora_utc", "")[:10]),
                        limpiar(item.get("producto")),
                        str(item.get("cantidad", 0)),
                        "Gs. {0:,.0f}".format(precio),
                        "Gs. {0:,.0f}".format(costo),
                        "Gs. {0:,.0f}".format(subtotal)
                    ])
            
            # Tabla estilizada
            tabla = Table(data, colWidths=[60, 70, 100, 40, 70, 70, 70])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#333333')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])
            ]))
            elementos.append(tabla)
            
            # Construir
            doc.build(elementos)
            
            # Verificación: Comprobar si el archivo se creó correctamente
            import os
            if os.path.exists(ruta) and os.path.getsize(ruta) > 0:
                messagebox.showinfo("Éxito", "Reporte generado correctamente.")
            else:
                raise Exception("El archivo generado está vacío.")
                
        except Exception as e:
            messagebox.showerror("Error de Exportación", "Detalle técnico: {0}".format(str(e)))

    def _construir_grilla_profesional(self, datos):
        import tkinter as tk
        from tkinter import ttk
        
        # Configuración estilo Clam para personalización profunda
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background="#1E1E1E", fieldbackground="#1E1E1E", foreground="white", rowheight=35, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#333333", foreground="white", font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview", background=[('selected', '#2ECC71')])

        frame = tk.Frame(self.ventana, bg="#1E1E1E")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(20, 5))
        
        columnas = ("id", "fecha", "producto", "cant", "p_unit", "costo", "total")
        self.tree = ttk.Treeview(frame, columns=columnas, show="headings", selectmode="browse")
        
        # Configuración columnas (Centradas para consistencia)
        configs = {
            "id": {"text": "TICKET ID", "width": 80},
            "fecha": {"text": "FECHA/HORA UTC", "width": 180},
            "producto": {"text": "PRODUCTO", "width": 250},
            "cant": {"text": "CANT", "width": 60},
            "p_unit": {"text": "P. UNIT", "width": 120},
            "costo": {"text": "COSTO REPO", "width": 120},
            "total": {"text": "TOTAL LÍNEA", "width": 120}
        }
        
        for col in columnas:
            self.tree.heading(col, text=configs[col]["text"])
            self.tree.column(col, width=configs[col]["width"], anchor="center")
        
        # Zebra Striping
        self.tree.tag_configure('par', background='#252525')
        self.tree.tag_configure('impar', background='#1E1E1E')
        
        scroll_y = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Llenado de datos
        if "ventas_registradas" in datos:
            for index, venta in enumerate(datos["ventas_registradas"]):
                tag = 'par' if index % 2 == 0 else 'impar'
                ticket_id = venta.get("ticket_id", "")
                fecha = venta.get("fecha_hora_utc", "")
                
                for i, item in enumerate(venta.get("items", [])):
                    self.tree.insert("", "end", tags=(tag,), values=(
                        ticket_id if i == 0 else "",
                        fecha if i == 0 else "",
                        item.get("producto", ""),
                        item.get("cantidad", 0),
                        "Gs. {0:,.0f}".format(item.get("precio_unitario", 0)),
                        "Gs. {0:,.0f}".format(item.get("costo_adquisicion_historico", 0)),
                        "Gs. {0:,.0f}".format(item.get("subtotal_linea", 0))
                    ))

    def _construir_footer_financiero(self, datos):
        import tkinter as tk
        
        # Lógica de cálculo financiero ajustada:
        # Retorno = Suma total de (Costo Histórico * Cantidad)
        # Beneficio = Total Ventas - Retorno
        
        total_ventas = 0.0
        total_costos = 0.0 # Este valor representa el 'Retorno' solicitado
        
        ventas = datos.get("ventas_registradas", [])
        for venta in ventas:
            for item in venta.get("items", []):
                # Acumulado de ventas
                total_ventas += item.get("subtotal_linea", 0)
                # Acumulado de costos (Costo Reposición)
                costo_unitario = item.get("costo_adquisicion_historico", 0)
                cantidad = item.get("cantidad", 0)
                total_costos += (costo_unitario * cantidad)

        beneficio_neto = total_ventas - total_costos
        
        # Frame del Footer
        frame_footer = tk.Frame(self.ventana, bg="#1E1E1E", bd=1, relief="flat")
        frame_footer.pack(fill=tk.X, padx=20, pady=(5, 20))
        
        # Definición de indicadores con las nuevas etiquetas solicitadas
        kpis = [
            ("TOTAL VENTAS", total_ventas),
            ("RETORNO (COSTO REPO)", total_costos),
            ("BENEFICIO NETO", beneficio_neto)
        ]
        
        for label, valor in kpis:
            panel = tk.Frame(frame_footer, bg="#252525", padx=10, pady=10)
            panel.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)
            
            tk.Label(panel, text=label, bg="#252525", fg="#A0A0A0", font=("Segoe UI", 9)).pack()
            tk.Label(panel, text="Gs. {0:,.0f}".format(valor), bg="#252525", fg="white", font=("Segoe UI", 14, "bold")).pack()

        # Botón de cierre
        tk.Button(self.ventana, text="Cerrar Reporte", command=self.ventana.destroy, 
                  bg="#333333", fg="white", bd=0, font=("Segoe UI", 10), height=2).pack(fill=tk.X, padx=20, pady=(0, 20))

class SelectorArchivosGUI:
    """Ventana intermedia para seleccionar un archivo específico de la lista."""
    def __init__(self, tipo_informe):
        try:
            tk = obtener_controlador_tkinter()
            self.ventana = tk.Toplevel()
            self.tipo_informe = tipo_informe
            self.ventana.title("SELECCIONAR ARCHIVO - {0}".format(tipo_informe.upper()))
            self.ventana.geometry("400x350")
            
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            self.ventana.configure(bg=COLOR_FONDO_PRINCIPAL)
            
            self._construir_interfaz()
        except Exception as e:
            print("[GUI-ERROR] Fallo en SelectorArchivos: {0}".format(e))

    def _construir_interfaz(self):
        tk = obtener_controlador_tkinter()
        from pos_gui.estilos import COLOR_FONDO_PANEL, COLOR_TEXTO_BLANCO, FUENTE_SUB_TITULO
        
        lbl = tk.Label(self.ventana, text="Archivos disponibles:", font=FUENTE_SUB_TITULO, fg=COLOR_TEXTO_BLANCO, bg=self.ventana["bg"])
        lbl.pack(pady=10)
        
        self.listbox = tk.Listbox(self.ventana, bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_BLANCO, bd=0)
        self.listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        # Cargar archivos desde el puente
        from pos_gui.interfaz_gui import listar_archivos_disponibles
        exito, resultado = listar_archivos_disponibles(self.tipo_informe)
        
        if exito:
            for archivo in resultado:
                self.listbox.insert(tk.END, archivo)
        else:
            from tkinter import messagebox
            messagebox.showerror("Error", resultado)
            self.ventana.destroy()
            
        btn_abrir = tk.Button(self.ventana, text="Abrir Reporte", command=self._abrir_seleccion)
        btn_abrir.pack(fill=tk.X, padx=20, pady=10)

    def _abrir_seleccion(self):
        try:
            seleccion = self.listbox.get(self.listbox.curselection())
            from pos_gui.interfaz_gui import leer_contenido_json_especifico
            from tkinter import messagebox
            
            exito, datos = leer_contenido_json_especifico(self.tipo_informe, seleccion)
            if exito:
                VisorJSONGUI(seleccion, datos)
            else:
                messagebox.showerror("Error", datos)
        except Exception:
            from tkinter import messagebox
            messagebox.showwarning("Aviso", "Seleccione un archivo de la lista.")

class SelectorInformesGUI:
    """Ventana raíz del módulo de informes."""
    def __init__(self):
        try:
            tk = obtener_controlador_tkinter()
            self.ventana = tk.Toplevel()
            self.ventana.title("AUDITORÍA DE INFORMES")
            self.ventana.geometry("400x400")
            
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            self.ventana.configure(bg=COLOR_FONDO_PRINCIPAL)
            
            self._construir_componentes()
        except Exception as e:
            print("[GUI-ERROR] Fallo en SelectorInformes: {0}".format(e))

    def _construir_componentes(self):
        tk = obtener_controlador_tkinter()
        from pos_gui.estilos import COLOR_TEXTO_BLANCO, FUENTE_TITULO
        
        tk.Label(self.ventana, text="TIPO DE REPORTE", font=FUENTE_TITULO, fg=COLOR_TEXTO_BLANCO, bg=self.ventana["bg"]).pack(pady=20)
        
        opciones = ["diario", "semanal", "mensual"]
        for opt in opciones:
            btn = tk.Button(self.ventana, text=opt.upper(), command=lambda o=opt: self._abrir_selector_archivos(o))
            btn.pack(fill=tk.X, padx=50, pady=5)

    def _abrir_selector_archivos(self, tipo):
        SelectorArchivosGUI(tipo)

# =============================================================================
# BLOQUE DE EJECUCIÓN AUTÓNOMA DE LABORATORIO (Pruebas de Aislamiento)
# =============================================================================
if __name__ == "__main__":
    try:
        # Corrección de ruta: Inyectar el directorio padre (sistema/) en el path
        # para que 'pos_gui' sea tratado como un paquete importable.
        import os
        import sys
        
        directorio_actual = os.path.dirname(os.path.abspath(__file__))
        directorio_padre = os.path.dirname(directorio_actual)
        
        if directorio_padre not in sys.path:
            sys.path.insert(0, directorio_padre)
            
        # Ahora, con el path corregido, podemos importar de forma segura
        import tkinter as tk
        from pos_gui.modulo_informes import SelectorInformesGUI # Importación interna segura
        
        # Lanzar Tk raíz simulado
        raiz_simulada = tk.Tk()
        raiz_simulada.withdraw()
        
        app_informes = SelectorInformesGUI()
        app_informes.ventana.protocol("WM_DELETE_WINDOW", raiz_simulada.destroy)
        
        raiz_simulada.mainloop()
        
    except Exception as e:
        print("Imposible ejecutar el módulo autónomo de informes: {0}".format(e))