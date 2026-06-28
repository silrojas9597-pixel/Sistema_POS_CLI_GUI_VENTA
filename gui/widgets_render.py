"""
Módulo: gui/widgets_render.py
Descripción: Fábrica ebanista y motor de renderizado de componentes visuales (Widgets).
             Aísla el diseño estético de los formularios, botones y rejillas de datos,
             siguiendo un estándar modular desacoplado.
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

def construir_formulario_registro(contenedor_padre):
    """
    Dibuja y estructura el panel de entrada de datos para la gestión de productos.
    Implementa Lazy Loading para las librerías gráficas nativas.
    Retorna el marco del formulario o una cadena de error categórica.
    """
    try:
        # Regla 1: Carga perezosa de la infraestructura gráfica
        import tkinter as tk
        from tkinter import ttk

        # =========================================================================
        # CONFIGURACIÓN DE INFRAESTRUCTURA DE ESTILOS OSCUROS - ESTÁNDAR ELITE MIT
        # =========================================================================
        try:
            estilo = ttk.Style()
            # Adoptamos el tema 'clam' como base maleable para la personalización avanzada
            estilo.theme_use("clam")

            # Definición centralizada de la paleta cromática (Tonos Oscuros)
            COLOR_FONDO_PAGINA = "#121212"    # Carbón absoluto para el fondo maestro
            COLOR_SUPERFICIE = "#1E1E1E"       # Grafito para contenedores y marcos
            COLOR_ENTRADAS = "#2D2D2D"         # Gris intermedio para campos de texto
            COLOR_TEXTO_PRIMARIO = "#FFFFFF"   # Blanco puro para alto contraste
            COLOR_TEXTO_MUTED = "#AAAAAA"      # Gris claro para etiquetas de campos
            COLOR_ACENTO_VERDE = "#00B074"     # Esmeralda industrial para acciones principales
            COLOR_BOTON_NORMAL = "#333333"     # Gris oscuro para botones estándar
            
            # Fuentes corporativas de escala legible
            FUENTE_TITULOS = ("Segoe UI", 10, "bold")
            FUENTE_TEXTOS = ("Segoe UI", 10, "normal")

            # 1. Configuración del Marco Maestro de la Ventana (Tk)
            contenedor_padre.configure(bg=COLOR_FONDO_PAGINA)

            # 2. Estilización de Marcos de Contenedores (LabelFrame y Frame)
            estilo.configure("TLabelframe", background=COLOR_FONDO_PAGINA, bordercolor=COLOR_ENTRADAS, borderwidth=1)
            estilo.configure("TLabelframe.Label", background=COLOR_FONDO_PAGINA, foreground=COLOR_ACENTO_VERDE, font=FUENTE_TITULOS)
            estilo.configure("TFrame", background=COLOR_FONDO_PAGINA)

            # 3. Estilización de Etiquetas de Texto (Labels)
            estilo.configure("TLabel", background=COLOR_FONDO_PAGINA, foreground=COLOR_TEXTO_MUTED, font=FUENTE_TEXTOS)

            # 4. Estilización de Cajas de Texto (Entries)
            estilo.configure("TEntry", fieldbackground=COLOR_ENTRADAS, foreground=COLOR_TEXTO_PRIMARIO, insertcolor=COLOR_TEXTO_PRIMARIO, borderwidth=1)
            estilo.map("TEntry", bordercolor=[("focus", COLOR_ACENTO_VERDE)])

            # 5. Estilización de Botones Dinámicos (Buttons)
            estilo.configure("TButton", background=COLOR_BOTON_NORMAL, foreground=COLOR_TEXTO_PRIMARIO, font=FUENTE_TITULOS, borderwidth=1, focuscolor="none")
            estilo.map("TButton", 
                       background=[("active", COLOR_ACENTO_VERDE), ("pressed", "#008F5D")],
                       foreground=[("active", COLOR_TEXTO_PRIMARIO)])

            # 6. Estilización de la Rejilla de Inventario (Treeview)
            estilo.configure("Treeview", background=COLOR_SUPERFICIE, fieldbackground=COLOR_SUPERFICIE, foreground=COLOR_TEXTO_PRIMARIO, rowheight=26, font=FUENTE_TEXTOS, borderwidth=0)
            estilo.configure("Treeview.Heading", background=COLOR_BOTON_NORMAL, foreground=COLOR_TEXTO_PRIMARIO, font=FUENTE_TITULOS, relief="flat")
            estilo.map("Treeview", background=[("selected", COLOR_ACENTO_VERDE)], foreground=[("selected", COLOR_TEXTO_PRIMARIO)])
            estilo.map("Treeview.Heading", background=[("active", COLOR_ENTRADAS)])

        except Exception as error_estilo:
            print("Advertencia interceptada en la inyección de estilos gráficos: {0}".format(error_estilo))

        # Contenedor local para el formulario con espaciado industrial
        marco_form = ttk.LabelFrame(contenedor_padre, text=" Gestión de Fichas de Inventario ", padding=15)
        marco_form.pack(fill="x", padx=10, pady=5)

        # Diccionario para almacenar las referencias de las cajas de texto de forma ordenada
        referencias_entradas = {}

        # Configuración de la cuadrícula adaptativa (Grid)
        marco_form.columnconfigure(1, weight=1)

        # Campo: Nombre del Producto
        ttk.Label(marco_form, text="Nombre del Producto (*):").grid(row=0, column=0, sticky="w", pady=4, padx=5)
        txt_nombre = ttk.Entry(marco_form)
        txt_nombre.grid(row=0, column=1, sticky="ew", pady=4, padx=5)
        referencias_entradas["nombre"] = txt_nombre

        # Campo: Detalle / Descripción
        ttk.Label(marco_form, text="Descripción/Detalle:").grid(row=1, column=0, sticky="w", pady=4, padx=5)
        txt_detalle = ttk.Entry(marco_form)
        txt_detalle.grid(row=1, column=1, sticky="ew", pady=4, padx=5)
        referencias_entradas["detalle"] = txt_detalle

        # Campo: Precio de Adquisición
        ttk.Label(marco_form, text="Costo Adquisición ($):").grid(row=2, column=0, sticky="w", pady=4, padx=5)
        txt_costo = ttk.Entry(marco_form)
        txt_costo.grid(row=2, column=1, sticky="ew", pady=4, padx=5)
        referencias_entradas["precio_adquisicion"] = txt_costo

        # Campo: Precio de Venta
        ttk.Label(marco_form, text="Precio Venta Público ($):").grid(row=3, column=0, sticky="w", pady=4, padx=5)
        txt_venta = ttk.Entry(marco_form)
        txt_venta.grid(row=3, column=1, sticky="ew", pady=4, padx=5)
        referencias_entradas["precio_venta"] = txt_venta

        # Campo: Stock Disponible
        ttk.Label(marco_form, text="Stock Inicial (Unidades):").grid(row=4, column=0, sticky="w", pady=4, padx=5)
        txt_stock = ttk.Entry(marco_form)
        txt_stock.grid(row=4, column=1, sticky="ew", pady=4, padx=5)
        referencias_entradas["stock"] = txt_stock

        # Retornamos el contenedor y las referencias de entrada para su captura posterior
        return marco_form, referencias_entradas

    except Exception as e:
        print("Anomalía interceptada durante el renderizado del formulario: {0}".format(e))
        return "FALLO_RENDERIZADO_FORMULARIO", None

def construir_tabla_inventario(contenedor_padre):
    """
    Estructura la rejilla de visualización tabular (Treeview) con barras de desplazamiento.
    """
    try:
        import tkinter as tk
        from tkinter import ttk

        # Contenedor maestro de la sección de visualización
        marco_tabla = ttk.LabelFrame(contenedor_padre, text=" Registro de Existencias en Tiempo Real ", padding=10)
        marco_tabla.pack(fill="both", expand=True, padx=10, pady=5)

        # Estructuración de columnas del estándar de base de datos
        columnas = ("id", "nombre", "detalle", "costo", "venta", "beneficio", "roi", "stock")
        
        tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", selectmode="browse")
        
        # Inyección de cabeceras estructuradas
        tabla.heading("id", text="ID")
        tabla.heading("nombre", text="Producto")
        tabla.heading("detalle", text="Detalle")
        tabla.heading("costo", text="Costo (Adq)")
        tabla.heading("venta", text="P. Venta")
        tabla.heading("beneficio", text="Margen ($)")
        tabla.heading("roi", text="ROI")
        tabla.heading("stock", text="Stock")

        # Configuración defensiva de dimensiones y escalabilidad de columnas
        tabla.column("id", width=50, minwidth=40, anchor="center")
        tabla.column("nombre", width=150, minwidth=100, anchor="w")
        tabla.column("detalle", width=200, minwidth=120, anchor="w")
        tabla.column("costo", width=90, minwidth=70, anchor="e")
        tabla.column("venta", width=90, minwidth=70, anchor="e")
        tabla.column("beneficio", width=90, minwidth=70, anchor="e")
        tabla.column("roi", width=70, minwidth=60, anchor="center")
        tabla.column("stock", width=70, minwidth=50, anchor="center")

        # Integración de barra de desplazamiento vertical integrada (Scrollbar)
        scroll_vertical = ttk.Scrollbar(marco_tabla, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=scroll_vertical.set)

        # Empaquetado optimizado para visualización masiva de datos
        scroll_vertical.pack(side="right", fill="y")
        tabla.pack(side="left", fill="both", expand=True)

        return marco_tabla, tabla

    except Exception as e:
        print("Anomalía interceptada durante el renderizado de la tabla: {0}".format(e))
        return "FALLO_RENDERIZADO_REJILLA", None

def construir_botonera_acciones(contenedor_padre, manejador_eventos_dict):
    """
    Construye de manera modular la barra de herramientas y enlaza las acciones
    directamente con las funciones de callback provistas por el controlador.
    """
    try:
        import tkinter as tk
        from tkinter import ttk

        # Panel inferior horizontal para la botonera operacional
        marco_botones = ttk.Frame(contenedor_padre, padding=10)
        marco_botones.pack(fill="x", padx=10, pady=5)

        # Botón: Registrar / Guardar Cambios
        btn_registrar = ttk.Button(
            marco_botones, 
            text="Registrar Producto", 
            command=manejador_eventos_dict.get("registrar")
        )
        btn_registrar.pack(side="left", padx=5, expand=True, fill="x")

        # Botón: Modificar Seleccionado
        btn_modificar = ttk.Button(
            marco_botones, 
            text="Actualizar Ficha", 
            command=manejador_eventos_dict.get("actualizar")
        )
        btn_modificar.pack(side="left", padx=5, expand=True, fill="x")

        # Botón: Remover Elemento
        btn_eliminar = ttk.Button(
            marco_botones, 
            text="Eliminar Producto", 
            command=manejador_eventos_dict.get("eliminar")
        )
        btn_eliminar.pack(side="left", padx=5, expand=True, fill="x")

        # Botón: Limpiar Formulario/Campos
        btn_limpiar = ttk.Button(
            marco_botones, 
            text="Limpiar Consola Visual", 
            command=manejador_eventos_dict.get("limpiar")
        )
        btn_limpiar.pack(side="left", padx=5, expand=True, fill="x")

        return marco_botones

    except Exception as e:
        print("Anomalía interceptada durante el renderizado de acciones: {0}".format(e))
        return "FALLO_RENDERIZADO_ACCIONES"

def construir_menu_superior(raiz, manejador_eventos_dict):
    """
    Construye la barra de menús en la parte superior de la ventana maestra.
    Permite filtrar los registros de la rejilla de forma dinámica y desacoplada.
    """
    try:
        import tkinter as tk
        from tkinter import ttk
        from tkinter import simpledialog

        # Inicialización de la barra de menú principal
        barra_menu = tk.Menu(raiz)
        
        # Creación del menú desplegable "Filtros"
        menu_filtros = tk.Menu(barra_menu, tearoff=0)
        
        def disparar_busqueda_nombre():
            try:
                # Cuadro de diálogo interactivo para capturar el criterio del usuario
                termino = simpledialog.askstring(
                    "Filtrar Inventario", 
                    "Ingrese el nombre del producto a buscar (ej. gaseosa):"
                )
                if termino is not None:
                    callback_filtrar = manejador_eventos_dict.get("filtrar_nombre")
                    if callback_filtrar:
                        callback_filtrar(termino)
            except Exception as error_prompt:
                print("Anomalía en el diálogo de búsqueda: {0}".format(error_prompt))

        # Inyección de comandos operativos en el menú desplegable
        menu_filtros.add_command(label="Listar por nombre", command=disparar_busqueda_nombre)
        menu_filtros.add_separator()
        menu_filtros.add_command(
            label="Mostrar todo el inventario", 
            command=manejador_eventos_dict.get("mostrar_todo")
        )
        
        # Cascada de anclaje en la barra maestra
        barra_menu.add_cascade(label="Filtros e Informes", menu=menu_filtros)
        
        # Inyección directa en la configuración de la ventana raíz
        raiz.config(menu=barra_menu)
        return barra_menu

    except Exception as e:
        print("Anomalía interceptada al construir el menú superior: {0}".format(e))
        return None