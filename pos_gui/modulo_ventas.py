"""
Módulo: modulo_ventas.py (Dentro de pos_gui/)
Descripción: Panel visual interactivo de la terminal de facturación (Caja POS).
             Permite buscar productos, gestionar el carrito de compras dinámico
             y procesar transacciones consumiendo de forma segura el puente.
Licencia: MIT
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class PanelVentasGUI(tk.Frame):
    """
    Componente autónomo que se monta dentro del contenedor dinámico principal.
    Gobierna la interfaz del carrito, entradas de datos y cálculos financieros.
    """
    def __init__(self, contenedor_padre):
        try:
            # Cargar constantes de diseño estandarizadas
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL
            
            # Inicializar el Frame base heredado de tkinter
            tk.Frame.__init__(self, contenedor_padre, bg=COLOR_FONDO_PRINCIPAL)
            
            # Inicialización del estado interno del carrito de ventas
            self.items_carrito = [] # Almacena diccionarios con: id, nombre, precio, cantidad, subtotal
            
            # Construcción modular de la interfaz de usuario
            self._inicializar_componentes_esteticos()
            
            # Estado para autocompletado/dropdown
            self.dropdown_window = None
            self.listbox = None
            self._autocomplete_after_id = None
            self._autocomplete_map = []
            self._ultima_seleccion_autocomplete = None
            self._configurar_atajos_teclado()

        except Exception as e:
            print("[GUI-ERROR] Fallo crítico al instanciar el Panel de Ventas: {0}".format(e))

    def _inicializar_componentes_esteticos(self):
        """
        Distribuye la pantalla en dos columnas principales siguiendo la paleta corporativa.
        """
        try:
            from pos_gui.estilos import COLOR_FONDO_PRINCIPAL, COLOR_FONDO_PANEL, PAD_EXTERNO
            
            # 1. SECCIÓN IZQUIERDA: Grilla interactiva del Carrito de Compras
            self.seccion_izquierda = tk.Frame(self, bg=COLOR_FONDO_PRINCIPAL)
            self.seccion_izquierda.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=PAD_EXTERNO, pady=PAD_EXTERNO)
            self._construir_tabla_carrito()
            
            # 2. SECCIÓN DERECHA: Marcador digital de Totales y Entradas de Control
            self.seccion_derecha = tk.Frame(self, bg=COLOR_FONDO_PANEL, width=400)
            self.seccion_derecha.pack(side=tk.RIGHT, fill=tk.Y, padx=PAD_EXTERNO, pady=PAD_EXTERNO)
            self.seccion_derecha.pack_propagate(False)
            self._construir_controles_caja()
            
        except Exception as e:
            print("[GUI-ERROR] Error en el layout visual de ventas: {0}".format(e))

    def _construir_tabla_carrito(self):
        """
        Configura la grilla tabular nativa para renderizar los productos en cola de cobro.
        """
        try:
            from pos_gui.estilos import FUENTE_TEXTO
            
            # Configuración del contenedor de la tabla y scrollbar
            frame_tabla = tk.Frame(self.seccion_izquierda, bg="#121212")
            frame_tabla.pack(fill=tk.BOTH, expand=True)
            
            columnas = ("id", "nombre", "precio", "cantidad", "subtotal")
            self.tabla_carrito = ttk.Treeview(frame_tabla, columns=columnas, show="headings", selectmode="browse")
            
            # Definición de cabeceras estructuradas
            self.tabla_carrito.heading("id", text="Código ID")
            self.tabla_carrito.heading("nombre", text="Descripción del Producto")
            self.tabla_carrito.heading("precio", text="Precio Unitario")
            self.tabla_carrito.heading("cantidad", text="Cant.")
            self.tabla_carrito.heading("subtotal", text="Subtotal")
            
            # Dimensionamiento proporcional de las columnas
            self.tabla_carrito.column("id", width=90, anchor="center")
            self.tabla_carrito.column("nombre", width=250, anchor="w")
            self.tabla_carrito.column("precio", width=100, anchor="e")
            self.tabla_carrito.column("cantidad", width=60, anchor="center")
            self.tabla_carrito.column("subtotal", width=110, anchor="e")
            
            # Barra de desplazamiento vertical para flujos extensos de productos
            scroll_v = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tabla_carrito.yview)
            self.tabla_carrito.configure(yscrollcommand=scroll_v.set)
            
            scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
            self.tabla_carrito.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # Botón inferior para remover elementos (Se corrigió padding por padx/pady)
            from pos_gui.estilos import COLOR_ALERTA, COLOR_TEXTO_BLANCO
            btn_remover = tk.Button(
                self.seccion_izquierda, text="❌ Quitar Ítem Seleccionado", bg=COLOR_ALERTA,
                fg=COLOR_TEXTO_BLANCO, font=FUENTE_TEXTO, bd=0, padx=10, pady=5,
                command=self._accion_quitar_producto
            )
            btn_remover.pack(anchor="w", pady=10)
            
        except Exception as e:
            print("[GUI-ERROR] Fallo al estructurar la tabla de inventario visual: {0}".format(e))

    def _construir_controles_caja(self):
        """
        Pinta los widgets de entrada, etiquetas de guía y el totalizador digital gigante.
        """
        try:
            from pos_gui.estilos import (
                COLOR_FONDO_PANEL, COLOR_FONDO_INPUT, COLOR_TEXTO_BLANCO,
                COLOR_TEXTO_MUTADO, COLOR_PRIMARIO, FUENTE_SUB_TITULO,
                FUENTE_TEXTO, FUENTE_DIGITAL, PAD_INTERNO
            )
            
            # --- SECTOR DE ENTRADAS --- (Se corrigió px/pt por padx/pady en las etiquetas)
            lbl_prod = tk.Label(self.seccion_derecha, text="Buscar Código ID o Nombre:", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_MUTADO, font=FUENTE_TEXTO)
            lbl_prod.pack(anchor="w", padx=PAD_INTERNO, pady=(15, 0))
            
            self.entry_busqueda = tk.Entry(self.seccion_derecha, bg=COLOR_FONDO_INPUT, fg=COLOR_TEXTO_BLANCO, insertbackground="white", font=FUENTE_TEXTO, bd=1, relief=tk.FLAT)
            self.entry_busqueda.pack(fill=tk.X, padx=PAD_INTERNO, pady=5)
            # Bindings para autocompletado (dropdown)
            self.entry_busqueda.bind("<KeyRelease>", self._on_entry_keyrelease)
            self.entry_busqueda.bind("<Down>", self._on_entry_down)
            self.entry_busqueda.bind("<FocusOut>", lambda e: self.after(150, self._ocultar_dropdown))
            
            lbl_cant = tk.Label(self.seccion_derecha, text="Cantidad a Cargar:", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_MUTADO, font=FUENTE_TEXTO)
            lbl_cant.pack(anchor="w", padx=PAD_INTERNO, pady=(5, 0))
            
            self.entry_cantidad = tk.Entry(self.seccion_derecha, bg=COLOR_FONDO_INPUT, fg=COLOR_TEXTO_BLANCO, insertbackground="white", font=FUENTE_TEXTO, bd=1, relief=tk.FLAT)
            self.entry_cantidad.pack(fill=tk.X, padx=PAD_INTERNO, pady=5)
            self.entry_cantidad.insert(0, "1") # Valor predeterminado unitario
            
            # Botón para añadir (Se corrigió padding por padx/pady)
            self.btn_agregar = tk.Button(
                self.seccion_derecha, text="➕ Añadir al Carrito", bg=COLOR_PRIMARIO,
                fg=COLOR_TEXTO_BLANCO, font=FUENTE_SUB_TITULO, bd=0, padx=10, pady=8,
                command=self._accion_agregar_producto
            )
            self.btn_agregar.pack(fill=tk.X, padx=PAD_INTERNO, pady=15)
            
            # --- VISOR DIGITAL DE TOTAL --- (Se corrigió px/pt por padx/pady)
            lbl_total_titulo = tk.Label(self.seccion_derecha, text="TOTAL GENERAL:", bg=COLOR_FONDO_PANEL, fg=COLOR_TEXTO_MUTADO, font=FUENTE_TEXTO)
            lbl_total_titulo.pack(anchor="w", padx=PAD_INTERNO, pady=(30, 0))
            
            self.lbl_total_pantalla = tk.Label(
                self.seccion_derecha, text="Gs. 0", bg="#000000", 
                fg=COLOR_PRIMARIO, font=FUENTE_DIGITAL, anchor="e", padx=10, pady=15
            )
            self.lbl_total_pantalla.pack(fill=tk.X, padx=PAD_INTERNO, pady=5)
            
            # --- ACCIÓN DE CIERRE DE FACTURA --- (Se corrigió padding por padx/pady)
            self.btn_facturar = tk.Button(
                self.seccion_derecha, text="💳 PROCESAR COBRO", bg="#27AE60",
                fg=COLOR_TEXTO_BLANCO, font=FUENTE_SUB_TITULO, bd=0, padx=10, pady=12,
                command=self._abrir_ventana_calculo_vuelto
            )
            self.btn_facturar.pack(fill=tk.X, side=tk.BOTTOM, padx=PAD_INTERNO, pady=20)
            
        except Exception as e:
            print("[GUI-ERROR] Impossible mapear controles de caja del operador: {0}".format(e))

    def _accion_agregar_producto(self):
        """
        Consulta defensivamente el puente de la interfaz vía Lazy Loading y monta el producto.
        """
        try:
            criterio = self.entry_busqueda.get().strip()
            cant_texto = self.entry_cantidad.get().strip()
            
            if not criterio:
                messagebox.showwarning("Caja Vacía", "Debe introducir un término de búsqueda (ID o Nombre).")
                return
            
            # Validación blindada de tipos de datos de cantidad
            try:
                cantidad = int(cant_texto)
                if cantidad <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Error de Entrada", "La cantidad debe ser un número entero mayor a cero.")
                return
            
            # Regla 1: Lazy Loading Estricto hacia el puente del paquete
            from pos_gui.interfaz_gui import buscar_producto_por_criterio
            selected_auto = self._ultima_seleccion_autocomplete
            if selected_auto and selected_auto[1] == criterio:
                id_p = selected_auto[0]
                detalle_p = selected_auto[2]
                precio_p = float(selected_auto[3])
                stock_p = int(selected_auto[4])
            else:
                # Ejecutar consulta a la infraestructura SQLite
                resultados = buscar_producto_por_criterio(criterio)
                
                if not resultados:
                    plantilla_vacio = "No se localizó ningún artículo coincidente con el término: '{0}'."
                    messagebox.showwarning("Sin Coincidencias", plantilla_vacio.format(criterio))
                    return
                
                # Si existen múltiples coincidencias, se toma el primer registro del set por simplicidad
                prod_seleccionado = resultados[0]
                
                # Extraer mapeo del núcleo (Estructura: ID, Detalle, Precio, Stock)
                id_p = prod_seleccionado[0]
                detalle_p = prod_seleccionado[1]
                precio_p = float(prod_seleccionado[2])
                stock_p = int(prod_seleccionado[3])
            
            if stock_p < cantidad:
                plantilla_stock = "Operación abortada por existencias insuficientes.\nStock actual: {0} unidades."
                messagebox.showwarning("Quiebre de Stock", plantilla_stock.format(stock_p))
                return
                
            # Verificar si el ítem ya se encuentra en el carrito de compras actual
            encontrado = False
            for item in self.items_carrito:
                if item["id"] == id_p and item.get("detalle") == detalle_p:
                    nueva_cant = item["cantidad"] + cantidad
                    if nueva_cant > stock_p:
                        messagebox.showwarning("Límite de Stock", "La acumulación solicitada supera el inventario disponible.")
                        return
                    item["cantidad"] = nueva_cant
                    item["subtotal"] = nueva_cant * precio_p
                    encontrado = True
                    break
            
            if not encontrado:
                subtotal_p = cantidad * precio_p
                self.items_carrito.append({
                    "id": id_p,
                    "detalle": detalle_p,
                    "precio": precio_p,
                    "cantidad": cantidad,
                    "subtotal": subtotal_p
                })
                
            # Actualizar componentes de la vista y resetear entradas de control
            self._refrescar_componentes_tabla()
            self.entry_busqueda.delete(0, tk.END)
            self.entry_cantidad.delete(0, tk.END)
            self.entry_cantidad.insert(0, "1")
            
        except Exception as e:
            messagebox.showerror("Anomalía Capturada", "Fallo al anexar producto a la cola de venta: {0}".format(e))

    def _accion_quitar_producto(self):
        """
        Remueve de forma quirúrgica el ítem apuntado por el cursor del operador dentro del Treeview.
        """
        try:
            seleccion = self.tabla_carrito.selection()
            if not seleccion:
                messagebox.showwarning("Remoción Inválida", "Seleccione un producto de la tabla para quitarlo.")
                return
                
            item_id_visual = self.tabla_carrito.item(seleccion)["values"][0]
            
            # Filtrar el arreglo del carrito interno removiendo el objeto coincidente
            self.items_carrito = [item for item in self.items_carrito if str(item["id"]) != str(item_id_visual)]
            
            self._refrescar_componentes_tabla()
            
        except Exception as e:
            messagebox.showerror("Error Interno", "No se pudo purgar el elemento de la grilla: {0}".format(e))

    def _refrescar_componentes_tabla(self):
        """
        Limpia y redibuja la grilla de Tkinter basándose en el estado del carrito interno.
        """
        try:
            # Limpieza física del Treeview
            for i in self.tabla_carrito.get_children():
                self.tabla_carrito.delete(i)
                
            total_acumulado = 0.0
            
            # Inyección limpia de registros en las celdas
            for item in self.items_carrito:
                self.tabla_carrito.insert("", tk.END, values=(
                    item["id"],
                    item.get("detalle", ""),
                    "Gs. {0:,.0f}".format(item["precio"]),
                    item["cantidad"],
                    "Gs. {0:,.0f}".format(item["subtotal"])
                ))
                total_acumulado += item["subtotal"]
                
            # Seteo dinámico del visor digital formateado con separadores de miles
            plantilla_visor = "Gs. {0:,.0f}"
            self.lbl_total_pantalla.configure(text=plantilla_visor.format(total_acumulado))
            
        except Exception as e:
            print("[GUI-ERROR] Fallo al redibujar el entorno de datos del carrito: {0}".format(e))

    def _accion_finalizar_venta(self):
        """
        Valida el carrito, extrae el desglose de artículos en cola y delega
        la inserción atómica hacia el puente de aislamiento 'interfaz_gui'.
        """
        try:
            if not self.items_carrito:
                messagebox.showwarning("Carrito Vacío", "No hay artículos cargados para procesar un cobro.")
                return
                
            # Calcular el balance total de la operación actual
            total = sum(item["subtotal"] for item in self.items_carrito)
            
            plantilla_confirma = "¿Confirmar cobro por un total de Gs. {0:,.0f}?"
            confirmar = messagebox.askyesno("Confirmación de Caja", plantilla_confirma.format(total))
            
            if confirmar:
                # Importación perezosa local del puente de persistencia GUI para optimizar rendimiento
                from pos_gui.interfaz_gui import registrar_transaccion_venta
                
                # Preparar la estructura de dades pura optimizada para el motor SQL
                lista_detalles = []
                for item in self.items_carrito:
                    lista_detalles.append({
                        "producto_id": int(item["id"]),
                        "cantidad": int(item["cantidad"]),
                        "precio_unitario": float(item["precio"])
                    })
                
                # Ejecutar la transacción a través del túnel de datos de la interfaz
                exito, mensaje = registrar_transaccion_venta(total, lista_detalles)
                
                if exito:
                    messagebox.showinfo("Operación Exitosa", "Transacción registrada correctamente en la base de datos.")
                    # Limpiar el estado del carrito visual al finalizar de manera óptima
                    self.items_carrito = []
                    self._refrescar_componentes_tabla()
                else:
                    plantilla_error = "No se pudo consolidar la venta.\nDetalle: {0}"
                    messagebox.showerror("Fallo de Persistencia", plantilla_error.format(mensaje))
                
        except Exception as e:
            plantilla_critic = "Fallo crítico al liquidar la transacción de entrada: {0}"
            messagebox.showerror("Error en Facturación", plantilla_critic.format(e))

    # ---------------------- AUTOCOMPLETADO / DROPDOWN ----------------------
    def _on_entry_keyrelease(self, event):
        try:
            if event.keysym in ("Up", "Down", "Return", "Escape"):
                return
            self._ultima_seleccion_autocomplete = None
            if self._autocomplete_after_id:
                try:
                    self.after_cancel(self._autocomplete_after_id)
                except Exception:
                    pass
            self._autocomplete_after_id = self.after(250, lambda: self._perform_autocomplete(self.entry_busqueda.get().strip()))
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] KeyRelease: {0}".format(e))

    def _on_entry_down(self, event):
        try:
            # Si el dropdown de autocompletado está activo, el foco va al listbox
            if self.listbox and self.dropdown_window:
                self.listbox.focus_set()
                if self.listbox.size() > 0:
                    self.listbox.selection_clear(0, tk.END)
                    self.listbox.selection_set(0)
                    self.listbox.activate(0)
                    self.listbox.see(0)
                return "break"
            else:
                # --- MODIFICACIÓN: Si no hay dropdown activo, baja fluidamente a cantidad ---
                self._pasar_foco_a_cantidad(event)
        except Exception:
            pass

    def _perform_autocomplete(self, termino):
        try:
            if not termino:
                self._ocultar_dropdown()
                return
            from pos_gui.interfaz_gui import buscar_productos_para_autocompletado
            resultados = buscar_productos_para_autocompletado(termino, limite=8)
            if not resultados:
                self._ocultar_dropdown()
                return
            self._mostrar_dropdown(resultados)
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Buscar: {0}".format(e))
            self._ocultar_dropdown()

    def _mostrar_dropdown(self, resultados):
        try:
            if self.dropdown_window:
                try:
                    self.dropdown_window.destroy()
                except Exception:
                    pass
                self.dropdown_window = None
                self.listbox = None

            self.dropdown_window = tk.Toplevel(self.seccion_derecha)
            self.dropdown_window.wm_overrideredirect(True)
            
            # Control defensivo de foco para la ventana flotante completa
            self.dropdown_window.bind("<FocusOut>", self._on_dropdown_focus_out)

            x = self.entry_busqueda.winfo_rootx()
            y = self.entry_busqueda.winfo_rooty() + self.entry_busqueda.winfo_height()
            width = max(self.entry_busqueda.winfo_width(), 200)
            altura = min(24 * len(resultados), 200)
            self.dropdown_window.wm_geometry("%dx%d+%d+%d" % (width, altura, x, y))

            frame = tk.Frame(self.dropdown_window, bd=1, relief=tk.SOLID)
            frame.pack(fill=tk.BOTH, expand=True)

            scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL)
            self.listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, activestyle='none')
            scrollbar.config(command=self.listbox.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            self._autocomplete_map = []
            for r in resultados:
                try:
                    id_, nombre, detalle, precio_vta, stock = r
                except Exception:
                    continue
                linea = "%s — %s" % (nombre, (detalle or "")[0:60])
                self.listbox.insert(tk.END, linea)
                self._autocomplete_map.append((id_, nombre, detalle, precio_vta, stock))

            # --- VINCULACIONES DE EVENTOS PROTEGIDAS ---
            self.listbox.bind("<ButtonRelease-1>", lambda e: self._on_listbox_click(e))
            self.listbox.bind("<Return>", lambda e: self._on_listbox_return(e))
            self.listbox.bind("<Escape>", lambda e: self._ocultar_dropdown())
            
            # CORRECCIÓN 1: El FocusOut del listbox ahora usa el validador inteligente en lugar del cierre directo
            self.listbox.bind("<FocusOut>", self._on_dropdown_focus_out)
            
            # CORRECCIÓN 2: Blindamos el FocusOut de la caja de texto para que no destruya la lista al abandonarla
            self.entry_busqueda.bind("<FocusOut>", self._on_dropdown_focus_out)
            
            # CORRECCIÓN 3: Vinculamos la flecha abajo del cuadro de búsqueda para transferir el foco limpiamente
            self.entry_busqueda.bind("<Down>", lambda e: self._enfocar_listbox_desde_entry())

            self.listbox.bind("<Up>", self._on_listbox_nav)
            self.listbox.bind("<Down>", self._on_listbox_nav)
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Mostrar dropdown: {0}".format(e))

    def _on_listbox_click(self, event):
        try:
            sel = self.listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            self._select_dropdown_index(idx)
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Click: {0}".format(e))

    def _on_listbox_return(self, event):
        try:
            sel = self.listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            self._select_dropdown_index(idx)
            return "break"
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Return: {0}".format(e))

    def _on_listbox_nav(self, event):
        try:
            return
        except Exception:
            pass

    def _select_dropdown_index(self, index):
        try:
            item = self._autocomplete_map[index]
            self.entry_busqueda.delete(0, tk.END)
            self.entry_busqueda.insert(0, item[2])
            self._ultima_seleccion_autocomplete = item
            self._ocultar_dropdown()
            try:
                self.entry_cantidad.focus_set()
            except Exception:
                pass
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Select index: {0}".format(e))

    def _ocultar_dropdown(self):
        try:
            if self.dropdown_window:
                try:
                    self.dropdown_window.destroy()
                except Exception:
                    pass
            self.dropdown_window = None
            self.listbox = None
            self._autocomplete_map = []
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Ocultar: {0}".format(e))

    def _configurar_atajos_teclado(self):
        """
        Registra los enlazadores de eventos de teclado (Event Binding) para 
        optimizar la velocidad operativa del cajero sin usar el mouse.
        """
        try:
            # ------------------------------------------------------------------
            # NAVEGACIÓN ENTRE CUADROS (Flechitas de dirección)
            # ------------------------------------------------------------------
            # NOTA: El evento <Down> de entry_busqueda se gestiona de forma centralizada 
            # en el método _on_entry_down para preservar la lógica del autocompletado.
            
            # Si está en Cantidad y presiona Flecha Arriba, regresa a Búsqueda
            self.entry_cantidad.bind("<Up>", self._pasar_foco_a_busqueda)
            self.entry_cantidad.bind("<Down>", self._pasar_foco_a_btn_agregar)
            
            # FLUJO POS RÁPIDO: Presionar Enter en Cantidad añade el ítem directo al carrito
            self.entry_cantidad.bind("<Return>", lambda e: self._accion_agregar_producto())
            self.entry_cantidad.bind("<KP_Enter>", lambda e: self._accion_agregar_producto())
            
            self.btn_agregar.bind("<Up>", self._pasar_foco_a_cantidad)
            self.btn_agregar.bind("<Down>", self._pasar_foco_a_btn_facturar)
            self.btn_agregar.bind("<Return>", lambda e: self._accion_agregar_producto())
            self.btn_agregar.bind("<KP_Enter>", lambda e: self._accion_agregar_producto())
            
            self.btn_facturar.bind("<Up>", self._pasar_foco_a_btn_agregar)
            self.btn_facturar.bind("<Return>", lambda e: self._abrir_ventana_calculo_vuelto())
            self.btn_facturar.bind("<KP_Enter>", lambda e: self._abrir_ventana_calculo_vuelto())
            
            # ------------------------------------------------------------------
            # CONFIRMACIÓN DE VENTA (Control + Enter Global)
            # ------------------------------------------------------------------
            # Vinculamos el Enter estándar y el Enter numérico combinados con Control
            # para procesar la transacción final de cobro de forma segura.
            self.bind_all("<Control-Return>", self._atajo_procesar_transaccion)
            self.bind_all("<Control-KP_Enter>", self._atajo_procesar_transaccion)
            
        except Exception as e:
            print("[KEY-BIND-ERROR] Error al configurar atajos: {0}".format(e))

    def _pasar_foco_a_cantidad(self, event):
        try:
            self.entry_cantidad.focus_set()
            self.entry_cantidad.selection_range(0, tk.END)
        except Exception:
            pass

    def _pasar_foco_a_btn_agregar(self, event):
        try:
            self.btn_agregar.focus_set()
        except Exception:
            pass

    def _pasar_foco_a_btn_facturar(self, event):
        try:
            self.btn_facturar.focus_set()
        except Exception:
            pass

    def _pasar_foco_a_busqueda(self, event):
        try:
            self.entry_busqueda.focus_set()
            self.entry_busqueda.selection_range(0, tk.END)
        except Exception:
            pass

    def _atajo_procesar_transaccion(self, event):
        """
        Intercepta el atajo de teclado global para invocar la liquidación del cobro.
        """
        try:
            # CORRECCIÓN: Se apunta al método real del archivo que consolida la base de datos
            self._accion_finalizar_venta()
        except Exception as e:
            print("[KEY-BIND-ERROR] No se pudo procesar la venta por teclado: {0}".format(e))

    def _on_dropdown_focus_out(self, event):
        """
        Intercepta la pérdida de foco para evitar que cierres internos entre la 
        caja de texto y la lista gatillen la destrucción prematura del dropdown.
        """
        try:
            # Micro-retraso asíncrono defensivo para permitir que Tkinter asiente el foco real
            self.after(50, self._validar_foco_con_retardo)
        except Exception:
            pass

    def _validar_foco_con_retardo(self):
        """
        Verifica la posición real del cursor antes de consolidar el cierre de la vista.
        """
        try:
            foco_actual = self.focus_get()
            
            # Si el foco sigue perteneciendo a la búsqueda o a la lista, se preserva el dropdown
            if foco_actual == self.entry_busqueda or foco_actual == self.listbox:
                return
                
            # Si el foco está verdaderamente fuera del ecosistema de búsqueda, se destruye
            self._ocultar_dropdown()
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Error al validar foco: {0}".format(e))

    def _enfocar_listbox_desde_entry(self):
        """
        Transfiere el cursor de forma segura desde el cuadro de texto hacia 
        el primer elemento de la lista de autocompletado.
        """
        try:
            if self.listbox:
                if self.listbox.size() > 0:
                    self.listbox.focus_set()
                    self.listbox.selection_clear(0, tk.END)
                    self.listbox.selection_set(0)
                    self.listbox.activate(0)
        except Exception as e:
            print("[AUTOCOMPLETE-ERROR] Error al enfocar lista: {0}".format(e))

    def _abrir_ventana_calculo_vuelto(self):
        """
        Levanta una ventana flotante modal (Toplevel) para capturar el efectivo
        entregado por el cliente y calcular el vuelto en tiempo real.
        """
        try:
            if not self.items_carrito:
                messagebox.showwarning("Caja Vacía", "No hay artículos en el carrito para procesar un cobro.")
                return

            total_operacion = sum(item["subtotal"] for item in self.items_carrito)

            # Regla de Oro: Lazy Loading para configuraciones estéticas y Tkinter
            import tkinter as tk
            from tkinter import messagebox
            from pos_gui.estilos import (
                COLOR_FONDO_PRINCIPAL, COLOR_TEXTO_BLANCO, 
                COLOR_PRIMARIO, FUENTE_SUB_TITULO
            )

            # 1. Configuración del contenedor flotante
            ventana_vuelto = tk.Toplevel(self)
            ventana_vuelto.title("Cierre de Operación - Efectivo")
            ventana_vuelto.geometry("420x480")
            ventana_vuelto.configure(bg=COLOR_FONDO_PRINCIPAL)
            ventana_vuelto.resizable(False, False)

            # Bloquear la interacción con la ventana de atrás (Comportamiento Modal)
            ventana_vuelto.transient(self)
            ventana_vuelto.grab_set()

            # 2. Despliegue del Total de la Venta
            lbl_total_tit = tk.Label(
                ventana_vuelto, text="TOTAL A ABONAR:", 
                font=("Segoe UI", 11, "bold"), bg=COLOR_FONDO_PRINCIPAL, fg="#A0A0A0"
            )
            lbl_total_tit.pack(pady=(25, 2))

            lbl_total_val = tk.Label(
                ventana_vuelto, text="Gs. {0:,.0f}".format(total_operacion), 
                font=("Consolas", 26, "bold"), bg=COLOR_FONDO_PRINCIPAL, fg=COLOR_PRIMARIO
            )
            lbl_total_val.pack(pady=(0, 15))

            # 3. Entrada de Texto para el Monto Entregado
            lbl_entregado = tk.Label(
                ventana_vuelto, text="EFECTIVO ENTREGADO:", 
                font=("Segoe UI", 11, "bold"), bg=COLOR_FONDO_PRINCIPAL, fg=COLOR_TEXTO_BLANCO
            )
            lbl_entregado.pack(pady=5)

            ent_entregado = tk.Entry(
                ventana_vuelto, font=("Consolas", 20, "bold"), 
                justify=tk.CENTER, bd=1, relief=tk.SOLID, bg="#FFFFFF", fg="#000000"
            )
            ent_entregado.pack(pady=5, padx=50, fill=tk.X)
            ent_entregado.focus_set()  # Foco automático para que el cajero digite directo

            # 4. Panel de Visualización Dinámica de Vuelto
            lbl_vuelto_tit = tk.Label(
                ventana_vuelto, text="VUELTO A ENTREGAR:", 
                font=("Segoe UI", 11, "bold"), bg=COLOR_FONDO_PRINCIPAL, fg="#A0A0A0"
            )
            lbl_vuelto_tit.pack(pady=(20, 2))

            lbl_vuelto_val = tk.Label(
                ventana_vuelto, text="Gs. 0", 
                font=("Consolas", 24, "bold"), bg=COLOR_FONDO_PRINCIPAL, fg="#27AE60"
            )
            lbl_vuelto_val.pack(pady=(0, 20))

            # 5. Lógica del motor de cálculo asíncrono / interactivo
            def calcular_cambio_en_tiempo_real(event):
                entrada_usuario = ent_entregado.get().strip()
                if not entrada_usuario:
                    lbl_vuelto_val.config(text="Gs. 0", fg="#27AE60")
                    return

                try:
                    # Limpieza elemental de caracteres por si ingresan puntos o comas
                    caracteres_limpios = "".join(c for c in entrada_usuario if c.isdigit())
                    if not caracteres_limpios:
                        lbl_vuelto_val.config(text="Gs. 0", fg="#27AE60")
                        return

                    efectivo_recibido = float(caracteres_limpios)
                    vuelto_calculado = efectivo_recibido - total_operacion

                    if vuelto_calculado >= 0:
                        lbl_vuelto_val.config(text="Gs. {0:,.0f}".format(vuelto_calculado), fg="#27AE60")
                    else:
                        lbl_vuelto_val.config(text="Falta: Gs. {0:,.0f}".format(abs(vuelto_calculado)), fg="#E74C3C")
                except ValueError:
                    lbl_vuelto_val.config(text="Formato inválido", fg="#E74C3C")

            # Enlazar la pulsación de teclas al motor de cálculo instantáneo
            ent_entregado.bind("<KeyRelease>", calcular_cambio_en_tiempo_real)

            # 6. Ejecución y Cierre Definitivo de la Transacción
            def procesar_finalizacion_pago():
                entrada_usuario = ent_entregado.get().strip()
                caracteres_limpios = "".join(c for c in entrada_usuario if c.isdigit())

                if not caracteres_limpios:
                    messagebox.showwarning("Falta Dato", "Debe ingresar el efectivo entregado por el cliente.")
                    return

                try:
                    efectivo_recibido = float(caracteres_limpios)
                    if efectivo_recibido < total_operacion:
                        messagebox.showwarning("Pago Insuficiente", "El dinero entregado no cubre el total de la venta.")
                        return

                    # Si el pago es válido, destruimos el cuadro modal e impactamos la base de datos
                    ventana_vuelto.destroy()
                    self._accion_finalizar_venta()

                except Exception as err_proc:
                    messagebox.showerror("Error de Cobro", "No se pudo procesar el pago: {0}".format(err_proc))

            # Botón de Confirmación Final de Caja
            btn_cobrar = tk.Button(
                ventana_vuelto, text="✔ COBRAR (FINALIZAR)", 
                bg="#27AE60", fg=COLOR_TEXTO_BLANCO, font=("Segoe UI", 12, "bold"),
                bd=0, pady=12, cursor="hand2", command=procesar_finalizacion_pago
            )
            btn_cobrar.pack(fill=tk.X, padx=50, pady=15)

            # Vincular la tecla ENTER física para agilizar la operación del cajero
            ventana_vuelto.bind("<Return>", lambda event: procesar_finalizacion_pago())

        except Exception as e:
            print("[GUI-VUELTO-ERROR] Falló la instanciación de la calculadora: {0}".format(e))