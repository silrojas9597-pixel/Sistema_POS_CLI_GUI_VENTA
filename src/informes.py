"""
Módulo: src/informes.py
Descripción: Subsistema independiente de auditoría analítica, exportación y lectura.
             Genera reportes financieros consolidados en formato JSON y PDF
             corporativo (Diario, Semanal, Mensual y Rango Personalizado) con 
             desglose de ítems, cálculo de costo de reposición y utilidad neta.
             Garantiza la portabilidad mediante Lazy Loading estricto y formateo 
             estético basado en .format() y líneas '==='.
Licencia: MIT
"""

import os
import sys

def limpiar_consola():
    """
    Detecta el sistema operativo y limpia la pantalla del terminal.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

# Ejecución obligatoria de limpieza al cargar el módulo en memoria
limpiar_consola()

def asegurar_estructura_directorios():
    """
    Garantiza defensivamente la existencia de la carpeta 'informes' en la raíz
    y sus subdirectorios analíticos.
    Retorna un diccionario con las rutas absolutas configuradas.
    """
    try:
        dir_src = os.path.dirname(os.path.abspath(__file__))
        dir_raiz = os.path.dirname(dir_src)
        dir_informes = os.path.join(dir_raiz, "informes")
        
        rutas = {
            "raiz_informes": dir_informes,
            "diario": os.path.join(dir_informes, "info_diario"),
            "semanal": os.path.join(dir_informes, "info_semanal"),
            "mensual": os.path.join(dir_informes, "info_mensual"),
            "personalizado": os.path.join(dir_informes, "info_personalizado")
        }
        
        for clave in rutas:
            if not os.path.exists(rutas[clave]):
                os.makedirs(rutas[clave])
                
        return rutas
    except Exception as e:
        print("[X] Error crítico de E/S al inicializar el árbol de carpetas: {0}".format(e))
        return None

def ejecutar_consulta_reporte(db_path, condicion_temporal):
    """
    Realiza una extracción relacional unificada (JOIN) optimizada mediante el índice 
    cronológico de la base de datos para compilar cabeceras y líneas de ticket.
    """
    import sqlite3 # Regla 1: Lazy Loading Estricto
    
    conexion = None
    try:
        conexion = sqlite3.connect(db_path, timeout=5.0)
        cursor = conexion.cursor()
        
        sql = (
            "SELECT v.id, v.total, v.creado_en, "
            "       dv.cantidad, dv.precio_unitario, dv.costo_unitario_historico, dv.total_linea, "
            "       p.nombre "
            "FROM ventas v "
            "LEFT JOIN detalles_ventas dv ON v.id = dv.venta_id "
            "LEFT JOIN productos p ON dv.producto_id = p.id "
            "WHERE {0} "
            "ORDER BY v.creado_en DESC, v.id DESC;"
        ).format(condicion_temporal)
        
        cursor.execute(sql)
        return cursor.fetchall()
    except sqlite3.Error as e:
        print("[X] Error en el motor SQLite durante la extracción analítica: {0}".format(e))
        return None
    finally:
        if conexion:
            conexion.close()

def procesar_y_guardar_json(rows, tipo_periodo, destino_carpeta):
    """
    Estructura las tuplas planas de la BD en un árbol jerárquico JSON,
    calcula la matriz contable de cierre y vuelca los datos al disco de forma atómica.
    """
    import json # Regla 1: Lazy Loading Estricto
    from datetime import datetime
    
    try:
        fecha_actual = datetime.now()
        stamp_archivo = fecha_actual.strftime("%Y-%m-%d_%H%M%S")
        stamp_legible = fecha_actual.strftime("%Y-%m-%d %H:%M:%S")
        
        tickets = {}
        
        # 1. Agrupación estructurada Maestro-Detalle en memoria
        for row in rows:
            v_id = row[0]
            v_total_cabecera = row[1] if row[1] is not None else 0.0
            v_fecha = row[2]
            
            cant = row[3]
            p_venta = row[4]
            c_costo_hist = row[5]
            t_linea = row[6]
            p_nombre = row[7]
            
            if v_id not in tickets:
                tickets[v_id] = {
                    "ticket_id": v_id,
                    "fecha_hora_utc": v_fecha,
                    "total_ticket": float(v_total_cabecera),
                    "items": []
                }
                
            if p_nombre is not None:
                tickets[v_id]["items"].append({
                    "producto": p_nombre,
                    "cantidad": int(cant),
                    "precio_unitario": float(p_venta),
                    "costo_adquisicion_historico": float(c_costo_hist),
                    "subtotal_linea": float(t_linea)
                })

        # 2. Computación de Totales Financieros
        total_ventas = 0.0
        total_acumulado_columna = 0.0
        
        lista_ventas = []
        for t_id in tickets:
            t_info = tickets[t_id]
            lista_ventas.append(t_info)
            total_ventas += t_info["total_ticket"]
            
            for item in t_info["items"]:
                total_acumulado_columna += (item["cantidad"] * item["costo_adquisicion_historico"])
                
        # Matriz Contable Real
        total_retorno_mercaderia = total_acumulado_columna
        total_beneficio = total_ventas - total_retorno_mercaderia
        
        # 3. Consolidación del esquema JSON definitivo
        reporte_final = {
            "metadatos_reporte": {
                "tipo_periodo": tipo_periodo,
                "fecha_generacion": stamp_legible,
                "volumen_transacciones": len(lista_ventas)
            },
            "ventas_registradas": lista_ventas,
            "resumen_financiero": {
                "total_ventas": round(total_ventas, 2),
                "total_retorno_mercaderia": round(total_retorno_mercaderia, 2),
                "total_beneficio": round(total_beneficio, 2)
            }
        }
        
        # 4. Escritura persistente física
        nombre_archivo = "reporte_{0}_{1}.json".format(tipo_periodo, stamp_archivo)
        ruta_salida = os.path.join(destino_carpeta, nombre_archivo)
        
        with open(ruta_salida, "w", encoding="utf-8") as f:
            json.dump(reporte_final, f, ensure_ascii=False, indent=2)
            
        return ruta_salida, reporte_final["resumen_financiero"]
    except Exception as e:
        print("[X] Colapso en la serialización o escritura del archivo JSON: {0}".format(e))
        return None, None

def generar_reporte_flujo(db_path, tipo_opcion, fecha_inicio=None, fecha_fin=None):
    """
    Controlador intermedio que asigna los filtros temporales de SQLite, 
    valida preexistencias cronológicas locales para reemplazo atómico y coordina el guardado.
    """
    from colorama import Fore, Style # Regla 1: Lazy Loading Estricto
    from datetime import datetime
    
    rutas_carpetas = asegurar_estructura_directorios()
    if not rutas_carpetas:
        return
        
    if tipo_opcion == "diario":
        condicion = "date(v.creado_en, 'localtime') = date('now', 'localtime')"
        destino = rutas_carpetas["diario"]
    elif tipo_opcion == "semanal":
        condicion = "date(v.creado_en, 'localtime') >= date('now', '-6 days', 'localtime')"
        destino = rutas_carpetas["semanal"]
    elif tipo_opcion == "mensual":
        condicion = "date(v.creado_en, 'localtime') >= date('now', '-29 days', 'localtime')"
        destino = rutas_carpetas["mensual"]
    elif tipo_opcion == "personalizado":
        condicion = "date(v.creado_en, 'localtime') BETWEEN '{0}' AND '{1}'".format(fecha_inicio, fecha_fin)
        destino = rutas_carpetas["personalizado"]
    else:
        return

    # --- VALIDACIÓN CONTROL DE ESTADO (REEMPLAZO ATÓMICO) ---
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    prefijo_hoy = "reporte_{0}_{1}".format(tipo_opcion, fecha_hoy)
    archivo_existente = None
    
    try:
        if os.path.exists(destino):
            for archivo in os.listdir(destino):
                if archivo.startswith(prefijo_hoy) and archivo.endswith(".json"):
                    archivo_existente = os.path.join(destino, archivo)
                    break
    except Exception as e:
        print(Fore.RED + "\n[X] Error defensivo al escanear el histórico del día: {0}".format(e))

    if archivo_existente:
        print(Fore.YELLOW + "\n[!] El informe analítico para este período ('{0}') ya fue generado el día de hoy.".format(tipo_opcion))
        confirmacion = input("¿Desea actualizar los datos y generar un nuevo reporte? (S/N): ").strip().upper()
        if confirmacion != "S":
            print("\n[-] Operación cancelada por el operador. Se conserva el reporte analítico previo.")
            return
        else:
            try:
                os.remove(archivo_existente)
                print(Fore.GREEN + "[✔] Reemplazo Atómico: Archivo previo del día eliminado físicamente con éxito.")
            except Exception as e:
                print(Fore.RED + "[X] Advertencia: No se pudo limpiar el archivo anterior: {0}. Procediendo...".format(e))
    # --- FIN VALIDACIÓN CONTROL DE ESTADO ---

    print("\n[i] Extrayendo datos desde el repositorio local...")
    filas = retry_rows = ejecutar_consulta_reporte(db_path, condicion)
    
    if filas is None:
        return
        
    if len(filas) == 0:
        print(Fore.YELLOW + "\n[!] No se encontraron transacciones en el período seleccionado ('{0}').".format(tipo_opcion))
        print("El archivo JSON analítico no será generado por ausencia de registros.")
        return
        
    ruta_final, totales = procesar_y_guardar_json(filas, tipo_opcion, destino)
    
    if ruta_final and totales:
        print(Fore.GREEN + "\n[✔] ¡Informe corporativo generado con éxito!")
        print("Ruta física: {0}".format(ruta_final))
        print("-" * 60)
        print(" (+) TOTAL VENTAS BRUTAS      : {0:<15.2f}".format(totales["total_ventas"]))
        print(" (-) TOTAL RETORNO MERCADERÍA : {0:<15.2f}".format(totales["total_retorno_mercaderia"]))
        print("-" * 60)
        print(" (=) TOTAL BENEFICIO NETO     : {0:<15.2f}".format(totales["total_beneficio"]))
        print("-" * 60)

def exportar_json_a_pdf(ruta_json):
    """
    Lee un archivo de reporte plano .json y compila una versión física en PDF
    utilizando ReportLab con alineación milimétrica y diseño de alta gama corporativa.
    """
    try:
        # Regla 1: Lazy Loading Estricto para dependencias externas de ReportLab
        import json
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from colorama import Fore
        
        # --- REDIRECCIÓN DINÁMICA AL ESCRITORIO DEL USUARIO ---
        ruta_home = os.path.expanduser("~")
        ruta_escritorio = os.path.join(ruta_home, "Desktop")
        nombre_pdf = os.path.basename(ruta_json).replace(".json", ".pdf")
        ruta_pdf = os.path.join(ruta_escritorio, nombre_pdf)
        # --- FIN REDIRECCIÓN ---
        
        with open(ruta_json, "r", encoding="utf-8") as f:
            datos = json.load(f)
            
        meta = datos.get("metadatos_reporte", {})
        ventas = datos.get("ventas_registradas", [])
        resumen = datos.get("resumen_financiero", {})
        
        # Inicialización del documento (Márgenes rígidos de 0.5 pulgadas para aprovechar espacio)
        doc = SimpleDocTemplate(
            ruta_pdf, 
            pagesize=letter,
            leftMargin=36, 
            rightMargin=36, 
            topMargin=36, 
            bottomMargin=36
        )
        
        story = []
        estilos = getSampleStyleSheet()
        
        # Definición de Estilos Tipográficos Propios (Basados en fuentes core estándar)
        estilo_titulo = ParagraphStyle(
            'DocTitle',
            parent=estilos['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=26,
            textColor=colors.HexColor('#1A365D'), # Azul Naval Corporativo
            spaceAfter=4
        )
        
        estilo_sub = ParagraphStyle(
            'DocSub',
            parent=estilos['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#4A5568') # Gris Sutil
        )
        
        estilo_tabla_header = ParagraphStyle(
            'TableHeader',
            parent=estilos['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=11,
            textColor=colors.white,
            alignment=1 # Centrado
        )
        
        estilo_celda = ParagraphStyle(
            'TableCell',
            parent=estilos['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=11,
            textColor=colors.HexColor('#2D3748')
        )

        estilo_celda_der = ParagraphStyle(
            'TableCellRight',
            parent=estilo_celda,
            alignment=2 # Alineación Derecha para valores monetarios
        )

        # 1. ENCABEZADO CORPORATIVO
        story.append(Paragraph("TOTALcapri — SISTEMA DE GESTIÓN", estilo_titulo))
        info_meta = "<b>AUDITORÍA DE INFORME HISTÓRICO:</b> {0}<br/>" \
                    "<b>FECHA EMISIÓN:</b> {1}<br/>" \
                    "<b>VOLUMEN TRANSACCIONES:</b> {2} Ventas procesadas<br/>" \
                    "<b>ARCHIVO ORIGEN:</b> {3}".format(
                        str(meta.get("tipo_periodo", "N/A")).upper(),
                        meta.get("fecha_generacion", "N/A"),
                        meta.get("volumen_transacciones", 0),
                        os.path.basename(ruta_json)
                    )
        story.append(Paragraph(info_meta, estilo_sub))
        story.append(Spacer(1, 15))
        
        # 2. TABLA MAESTRO-DETALLE DE TRANSACCIONES
        # Encabezados de columnas fijas (Suma total de anchos = 540 puntos, ancho perfecto para Letter)
        tabla_datos = [[
            Paragraph("<b>TICKET ID</b>", estilo_tabla_header),
            Paragraph("<b>FECHA / HORA UTC</b>", estilo_tabla_header),
            Paragraph("<b>PRODUCTO</b>", estilo_tabla_header),
            Paragraph("<b>CANT</b>", estilo_tabla_header),
            Paragraph("<b>P. UNIT</b>", estilo_tabla_header),
            Paragraph("<b>COSTO REPO</b>", estilo_tabla_header),
            Paragraph("<b>TOTAL LÍNEA</b>", estilo_tabla_header)
        ]]
        
        anchos_columnas = [55, 105, 145, 35, 65, 65, 70]
        
        if not ventas:
            # Fila dummy si no hay registros
            tabla_datos.append([Paragraph("Sin transacciones registradas en este archivo", estilo_celda), "", "", "", "", "", ""])
        else:
            for v in ventas:
                v_id = str(v.get("ticket_id", "N/A"))
                v_fecha = str(v.get("fecha_hora_utc", "N/A"))
                items = v.get("items", [])
                
                if not items:
                    sub_t = "${0:,.2f}".format(v.get("total_ticket", 0.0))
                    tabla_datos.append([
                        Paragraph(v_id, estilo_celda),
                        Paragraph(v_fecha, estilo_celda),
                        Paragraph("(Sin artículos asociados)", estilo_celda),
                        Paragraph("0", estilo_celda_der),
                        Paragraph("$0.00", estilo_celda_der),
                        Paragraph("$0.00", estilo_celda_der),
                        Paragraph(sub_t, estilo_celda_der)
                    ])
                else:
                    for idx, item in enumerate(items):
                        prod = str(item.get("producto", "N/A"))
                        cant = str(item.get("cantidad", 0))
                        p_u = "${0:,.2f}".format(item.get("precio_unitario", 0.0))
                        c_h = "${0:,.2f}".format(item.get("costo_adquisicion_historico", 0.0))
                        sub = "${0:,.2f}".format(item.get("subtotal_linea", 0.0))
                        
                        # Proyección limpia: El ID y la Fecha solo salen en la primera línea del ticket
                        if idx == 0:
                            tabla_datos.append([
                                Paragraph(v_id, estilo_celda),
                                Paragraph(v_fecha, estilo_celda),
                                Paragraph(prod, estilo_celda),
                                Paragraph(cant, estilo_celda_der),
                                Paragraph(p_u, estilo_celda_der),
                                Paragraph(c_h, estilo_celda_der),
                                Paragraph(sub, estilo_celda_der)
                            ])
                        else:
                            tabla_datos.append([
                                Paragraph("", estilo_celda),
                                Paragraph("", estilo_celda),
                                Paragraph(prod, estilo_celda),
                                Paragraph(cant, estilo_celda_der),
                                Paragraph(p_u, estilo_celda_der),
                                Paragraph(c_h, estilo_celda_der),
                                Paragraph(sub, estilo_celda_der)
                            ])
                            
        # Renderizado estético de la grilla ReportLab
        t_ventas = Table(tabla_datos, colWidths=anchos_columnas, repeatRows=1)
        estilo_grilla = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')), # Encabezado Azul Naval
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,0), 6),
            ('TOPPADDING', (0,0), (-1,0), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')), # Líneas sutiles gris claro
        ])
        
        # Aplicar filas alternadas estilo cebra para legibilidad analítica extrema
        for i in range(1, len(tabla_datos)):
            if i % 2 == 0:
                estilo_grilla.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F7FAFC'))
                
        t_ventas.setStyle(estilo_grilla)
        story.append(t_ventas)
        story.append(Spacer(1, 20))
        
        # 3. MATRIZ DE BALANCE FINANCIERO CONSOLIDADO (Cuadro de cierre al final)
        v_brutas = "${0:,.2f}".format(resumen.get("total_ventas", 0.0))
        v_costos = "${0:,.2f}".format(resumen.get("total_retorno_mercaderia", 0.0))
        v_neto = "${0:,.2f}".format(resumen.get("total_beneficio", 0.0))
        
        tabla_resumen_data = [
            [Paragraph("<b>(+) TOTAL FACTURADO / VENTAS BRUTAS:</b>", estilo_celda), Paragraph(v_brutas, estilo_celda_der)],
            [Paragraph("<b>(-) TOTAL COSTOS DE REPOSICIÓN:</b>", estilo_celda), Paragraph(v_costos, estilo_celda_der)],
            [Paragraph("<b>(=) EXCEDENTE / UTILIDAD NETA REAL:</b>", estilo_celda), Paragraph(v_neto, estilo_celda_der)]
        ]
        
        t_resumen = Table(tabla_resumen_data, colWidths=[220, 100])
        t_resumen.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#EDF2F7')), # Fondo destacado gris suave
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#4A5568')), # Borde rígido de control
            ('PADDING', (0,0), (-1,-1), 8),
            ('LINEBELOW', (0,0), (-1,1), 0.5, colors.HexColor('#CBD5E0')),
            ('BACKGROUND', (0,2), (-1,2), colors.HexColor('#E2E8F0')) # Resaltado extra para el Neto
        ]))
        
        # Alineación del cuadro a la derecha de la página
        t_contenedor = Table([[ "", t_resumen ]], colWidths=[220, 320])
        t_contenedor.setStyle(TableStyle([
            ('ALIGN', (1,0), (1,0), 'RIGHT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP')
        ]))
        
        story.append(t_contenedor)
        
        # Compilación física final del archivo PDF en el disco duro
        doc.build(story)
        print(Fore.GREEN + "\n[✔] PDF Exportado con éxito: {0}".format(os.path.basename(ruta_pdf)))
        input("Presione Enter para continuar...")
        
    except Exception as e:
        print(Fore.RED + "\n[X] Error crítico en el motor ReportLab al compilar el PDF: {0}".format(e))
        input("Presione Enter para continuar...")

def renderizar_json_estetico(ruta_archivo):
    """
    Abre y deserializa un archivo JSON de reporte, proyectando sus datos
    en pantalla de forma ebanista mediante alineaciones estrictas y separadores '==='.
    Permite al usuario interactuar para exportar el archivo directamente a PDF.
    """
    import json # Regla 1: Lazy Loading Estricto
    from colorama import Fore, Style
    
    while True:
        try:
            with open(ruta_archivo, "r", encoding="utf-8") as f:
                datos = json.load(f)
                
            meta = datos.get("metadatos_reporte", {})
            ventas = datos.get("ventas_registradas", [])
            resumen = datos.get("resumen_financiero", {})
            
            limpiar_consola()
            print(Fore.CYAN + "=========================================================================================================")
            print("{0:^105}".format(Fore.CYAN + "AUDITORÍA GENERAL Y DESGLOSE DE INFORME HISTÓRICO (.JSON)"))
            print(Fore.CYAN + "=========================================================================================================")
            print(" TIPO DE PERÍODO: {0:<20} | FECHA GENERACIÓN: {1:<25}".format(
                str(meta.get("tipo_periodo", "N/A")).upper(), 
                meta.get("fecha_generacion", "N/A")
            ))
            print(" ARCHIVO FUENTE : {0:<89}".format(os.path.basename(ruta_archivo)))
            print(" VOL. TRANSAC.  : {0:<89}".format(meta.get("volumen_transacciones", 0)))
            print(Fore.CYAN + "=========================================================================================================")
            
            plantilla_cabecera = " {0:<9}  {1:<19}  {2:<30}  {3:<5}  {4:<10}  {5:<10}  {6:<11}"
            print(plantilla_cabecera.format("TICKET ID", "FECHA / HORA UTC", "DESCRIPCIÓN PRODUCTO", "CANT", "P. UNIT", "COSTO REPO", "TOTAL LÍNEA"))
            print(Fore.CYAN + "---------------------------------------------------------------------------------------------------------")
            
            plantilla_fila = " {0:<9}  {1:<19}  {2:<30}  {3:<5}  ${4:<9.2f}  ${5:<9.2f}  ${6:<10.2f}"
            
            if not ventas:
                print("{0:^105}".format("(El archivo no contiene transacciones registrada)"))
            else:
                for v in ventas:
                    v_id = v.get("ticket_id", "N/A")
                    v_fecha = v.get("fecha_hora_utc", "N/A")
                    items = v.get("items", [])
                    
                    if not items:
                        print(plantilla_fila.format(v_id, v_fecha, "(Sin artículos)", 0, 0.0, 0.0, v.get("total_ticket", 0.0)))
                    else:
                        for idx, item in enumerate(items):
                            prod = item.get("producto", "N/A")[:30]
                            cant = item.get("cantidad", 0)
                            p_u = item.get("precio_unitario", 0.0)
                            c_h = item.get("costo_adquisicion_historico", 0.0)
                            sub = item.get("subtotal_linea", 0.0)
                            
                            if idx == 0:
                                print(plantilla_fila.format(v_id, v_fecha, prod, cant, p_u, c_h, sub))
                            else:
                                print(plantilla_fila.format("", "", prod, cant, p_u, c_h, sub))
                    print(Style.DIM + "-" * 105)
                    
            print(Fore.CYAN + "=========================================================================================================")
            print("{0:^105}".format(Fore.YELLOW + "MATRIZ DE BALANCE FINANCIERO CONSOLIDADO Y CONSERVADO EN DISCO"))
            print(Fore.CYAN + "=========================================================================================================")
            print(" (+) TOTAL FACTURADO / VENTAS BRUTAS : ${0:<20.2f}".format(resumen.get("total_ventas", 0.0)))
            print(" (-) TOTAL COSTOS DE REPOSICIÓN       : ${0:<20.2f}".format(resumen.get("total_retorno_mercaderia", 0.0)))
            print("-" * 105)
            print(" (=) EXCEDENTE / UTILIDAD NETA REAL  : ${0:<20.2f}".format(resumen.get("total_beneficio", 0.0)))
            print(Fore.CYAN + "=========================================================================================================")
            
            # --- INYECCIÓN DE LA NUEVA OPCIÓN DE NAVEGACIÓN Y EXPORTACIÓN Solicitada ---
            print(Fore.GREEN + " [1] Regresar al Índice de Archivos")
            print(Fore.YELLOW + " [2] Exportar este reporte guardado a PDF corporativo")
            print(Fore.CYAN + "=========================================================================================================")
            
            opcion_visor = input("Seleccione una opción de control (1-2): ").strip()
            
            if opcion_visor == "1":
                break
            elif opcion_visor == "2":
                exportar_json_a_pdf(ruta_archivo)
                break # Regresa al índice después de compilar
            else:
                print(Fore.RED + "\n[!] Opción inválida dentro del visor analítico.")
                input("Presione Enter para reintentar...")
                
        except Exception as e:
            print(Fore.RED + "\n[X] Error crítico al deserializar o procesar el archivo analítico: {0}".format(e))
            input("Presione Enter para continuar...")
            break

def listar_y_seleccionar_reporte(destino_carpeta, etiqueta):
    """
    Inspecciona la carpeta local solicitada, indexa numéricamente los JSONs
    disponibles y permite al usuario abrir uno específico mediante su ID de lista.
    """
    from colorama import Fore, Style # Regla 1: Lazy Loading Estricto
    
    while True:
        try:
            limpiar_consola()
            print(Fore.CYAN + "==========================================================")
            print("{0:^58}".format("HISTORIAL DE INFORMES: " + etiqueta.upper()))
            print(Fore.CYAN + "==========================================================")
            
            if not os.path.exists(destino_carpeta):
                print(" No se puede acceder al repositorio físico de esta categoría.")
                print(Fore.CYAN + "==========================================================")
                input("\nPresione Enter para regresar...")
                return
                
            archivos = [f for f in os.listdir(destino_carpeta) if f.endswith(".json")]
            archivos.sort(reverse=True) # Los reportes más nuevos se proyectan arriba
            
            if not archivos:
                print(" No se detectaron archivos analíticos (.json) en esta carpeta.")
                print(Fore.CYAN + "==========================================================")
                input("\nPresione Enter para regresar...")
                return
                
            for idx, archivo in enumerate(archivos, start=1):
                print(" [{0}] {1}".format(idx, archivo))
                
            print(Fore.CYAN + "----------------------------------------------------------")
            print(Fore.RED + " [0] Regresar al Menú de Exploración Histórica")
            print(Fore.CYAN + "==========================================================")
            
            seleccion = input("Seleccione el ID del reporte que desea auditar: ").strip()
            
            if seleccion == "0":
                break
                
            if seleccion.isdigit():
                idx_sel = int(seleccion)
                if 1 <= idx_sel <= len(archivos):
                    ruta_completa = os.path.join(destino_carpeta, archivos[idx_sel - 1])
                    renderizar_json_estetico(ruta_completa)
                else:
                    print(Fore.YELLOW + "\n[!] El ID seleccionado no se encuentra indexado en la lista.")
                    input("Presione Enter para reintentar...")
            else:
                print(Fore.YELLOW + "\n[!] Entrada inválida. Introduzca únicamente dígitos numéricos.")
                input("Presione Enter para reintentar...")
                
        except Exception as e:
            print(Fore.RED + "\n[X] Anomalía en la lectura del índice de archivos: {0}".format(e))
            input("Presione Enter para restablecer...")
            break

def mostrar_menu_explorador():
    """
    Submenú intermedio para segmentar la exploración de reportes por categorías temporales.
    """
    from colorama import Fore, Style # Regla 1: Lazy Loading Estricto
    
    rutas_carpetas = asegurar_estructura_directorios()
    if not rutas_carpetas:
        return

    while True:
        limpiar_consola()
        print(Fore.CYAN + "==========================================================")
        print(Fore.CYAN + "       EXPLORADOR E INSPECTOR DE REPORTES COMPILADOS       ")
        print(Fore.CYAN + "==========================================================")
        print(" 1. Explorar Historial Diario        (info_diario/)")
        print(" 2. Explorar Historial Semanal       (info_semanal/)")
        print(" 3. Explorar Historial Mensual       (info_mensual/)")
        print(" 4. Explorar Historial Personalizado (info_personalizado/)")
        print(Fore.CYAN + "----------------------------------------------------------")
        print(Fore.RED + " 0. Regresar al Panel Analítico Superior")
        print(Fore.CYAN + "==========================================================")
        
        opcion = input("Seleccione la categoría a explorar (0-4): ").strip()
        
        if opcion == "0":
            break
        elif opcion == "1":
            listar_y_seleccionar_reporte(rutas_carpetas["diario"], "Diarios")
        elif opcion == "2":
            listar_y_seleccionar_reporte(rutas_carpetas["semanal"], "Semanales")
        elif opcion == "3":
            listar_y_seleccionar_reporte(rutas_carpetas["mensual"], "Mensuales")
        elif opcion == "4":
            listar_y_seleccionar_reporte(rutas_carpetas["personalizado"], "Personalizados")
        else:
            print(Fore.YELLOW + "\n[!] Opción no paramétrica.")
            input("Presione Enter para continuar...")

def mostrar_menu_informes(db_path):
    """
    Despliega el panel interactivo por consola de auditoría financiera superior.
    """
    from colorama import Fore, Style # Regla 1: Lazy Loading Estricto
    
    while True:
        try:
            limpiar_consola()
            print(Fore.CYAN + "==========================================================")
            print(Fore.CYAN + "       PANEL DE AUDITORÍA FINANCIERA E INFORMES JSON       ")
            print(Fore.CYAN + "==========================================================")
            print(" 1. Generar Informe Analítico Diario (Hoy)")
            print(" 2. Generar Informe Analítico Semanal (Últimos 7 Días)")
            print(" 3. Generar Informe Analítico Mensual (Últimos 30 Días)")
            print(" 4. Generar Informe Analítico por Rango Personalizado")
            print(Fore.GREEN + " 5. Explorar y Leer Informes Históricos (.json)")
            print(Fore.CYAN + "----------------------------------------------------------")
            print(Fore.RED + " 0. Regresar al Menú Orquestador Principal")
            print(Fore.CYAN + "==========================================================")
            
            opcion = input("Seleccione el rango del reporte (0-5): ").strip()
            
            if opcion == "0":
                print("\nDesconectando panel de auditoría...")
                break
            elif opcion == "1":
                limpiar_consola()
                print("=== PROCESAMIENTO DE INFORME DIARIO ===")
                generar_reporte_flujo(db_path, "diario")
                input("\nPresione Enter para regresar al menú de informes...")
            elif opcion == "2":
                limpiar_consola()
                print("=== PROCESAMIENTO DE INFORME SEMANAL ===")
                generar_reporte_flujo(db_path, "semanal")
                input("\nPresione Enter para regresar al menú de informes...")
            elif opcion == "3":
                limpiar_consola()
                print("=== PROCESAMIENTO DE INFORME MENSUAL ===")
                generar_reporte_flujo(db_path, "mensual")
                input("\nPresione Enter para regresar al menú de informes...")
            elif opcion == "4":
                limpiar_consola()
                print("=== PROCESAMIENTO DE INFORME POR RANGO PERSONALIZADO ===")
                f_inicio = input("Ingrese la fecha de inicio (AAAA-MM-DD): ").strip()
                f_fin = input("Ingrese la fecha de fin    (AAAA-MM-DD): ").strip()
                
                if len(f_inicio) == 10 and len(f_fin) == 10:
                    generar_reporte_flujo(db_path, "personalizado", f_inicio, f_fin)
                else:
                    print(Fore.YELLOW + "\n[!] Estructura de fecha inválida. Asegúrese de utilizar el formato AAAA-MM-DD.")
                input("\nPresione Enter para regresar al menú de informes...")
            elif opcion == "5":
                mostrar_menu_explorador()
            else:
                print(Fore.YELLOW + "\n[!] Opción inválida. Introduzca un dígito comprendido entre 0 y 5.")
                input("Presione Enter para reintentar...")
                
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n\n[!] Operación interrumpida por el usuario. Regresando al núcleo...")
            break
        except Exception as e:
            print(Fore.RED + "\n[X] Error anómalo interceptado en el panel de reportes: {0}".format(e))
            input("Presione Enter para restablecer...")

if __name__ == "__main__":
    dir_actual = os.path.dirname(os.path.abspath(__file__))
    dir_raiz_prueba = os.path.dirname(dir_actual)
    db_prueba = os.path.join(dir_raiz_prueba, "datos.db")
    
    mostrar_menu_informes(db_prueba)