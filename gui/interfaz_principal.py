"""
Módulo: gui/interfaz_principal.py
Descripción: Ventana maestra y orquestador de ensamble de la interfaz gráfica (GUI).
             Ensambla formularios, tablas y botones, coordinando sus eventos
             con la capa de control lógico de manera robusta y desacoplada.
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

def actualizar_vista_tabla(tabla, ruta_db):
    """
    Vacía la rejilla visual e invoca perezosamente al generador del controlador
    para poblar las filas con los datos más recientes del repositorio.
    """
    try:
        # Limpieza previa de filas existentes en el Treeview
        for elemento in tabla.get_children():
            tabla.delete(elemento)
            
        from gui.controlador_gui import controlar_lectura_inventario  # Regla 1: Lazy Loading
        generador_datos = controlar_lectura_inventario(ruta_db)
        
        if isinstance(generador_datos, str):
            return "FALLO_INFRAESTRUCTURA_AL_LEER"
            
        if generador_datos:
            for item in generador_datos:
                # Estructura del ítem: id, nombre, detalle, precio_adq, precio_vta, beneficio, roi, stock
                id_prod = item[0]
                nombre = item[1]
                detalle = item[2] if item[2] else ""
                costo = "${0:.2f}".format(item[3])
                venta = "${0:.2f}".format(item[4])
                beneficio = "${0:.2f}".format(item[5])
                roi = "{0:.2f}%".format(item[6])
                stock = item[7]
                
                # Inserción alineada en la rejilla visual
                tabla.insert(
                    "", 
                    "end", 
                    iid=str(id_prod), 
                    values=(id_prod, nombre, detalle, costo, venta, beneficio, roi, stock)
                )
        return "TABLA_SINCRONIZADA_CON_EXITO"
    except Exception as e:
        print("Anomalía interceptada al sincronizar rejilla visual: {0}".format(e))
        return "ERROR_INTERNO_SINCRONIZACION"

def al_seleccionar_fila(event, tabla, referencias_entradas):
    """
    Captura el evento de selección de la tabla y mapea de forma segura los valores
    hacia los campos de entrada de texto del formulario para su edición rápida.
    """
    try:
        seleccion = tabla.selection()
        if not seleccion:
            return "SIN_SELECCION_ACTIVA"
            
        id_registro = seleccion[0]
        valores = tabla.item(id_registro, "values")
        
        if valores:
            # Limpieza absoluta de los campos antes de inyectar los nuevos valores
            referencias_entradas["nombre"].delete(0, "end")
            referencias_entradas["detalle"].delete(0, "end")
            referencias_entradas["precio_adquisicion"].delete(0, "end")
            referencias_entradas["precio_venta"].delete(0, "end")
            referencias_entradas["stock"].delete(0, "end")
            
            # Inyección limpia removiendo formateos estéticos de moneda
            referencias_entradas["nombre"].insert(0, valores[1])
            referencias_entradas["detalle"].insert(0, valores[2])
            referencias_entradas["precio_adquisicion"].insert(0, valores[3].replace("$", ""))
            referencias_entradas["precio_venta"].insert(0, valores[4].replace("$", ""))
            referencias_entradas["stock"].insert(0, valores[7])
            
        return "MAPEADO_DE_FILA_COMPLETADO"
    except Exception as e:
        print("Anomalía interceptada al mapear selección de Treeview: {0}".format(e))
        return "ERROR_AL_MAPEAR_SELECCION"

def lanzar_interfaz_grafica(ruta_db, ruta_sql):
    """
    Inicializa el bucle de la GUI, monta los componentes e intercepta
    con el controlador las acciones operativas del usuario.
    """
    try:
        # Regla 1: Lazy Loading radical de componentes gráficos
        import tkinter as tk
        from tkinter import ttk
        from tkinter import messagebox
        
        from gui.controlador_gui import (
            controlar_inicializacion_sistema,
            controlar_registro_producto,
            controlar_actualizacion_producto,
            controlar_eliminacion_individual
        )
        from gui.widgets_render import (
            construir_formulario_registro,
            construir_tabla_inventario,
            construir_botonera_acciones,
            construir_menu_superior
        )

        # Configuración e inicialización de la ventana raíz (Master Frame)
        raiz = tk.Tk()
        raiz.title("Sistema Modular POS de Alta Gama - Control de Inventario")
        raiz.geometry("1000x690")
        raiz.minsize(880, 580)

        # Verificación defensiva e inicialización de tablas mediante el controlador
        estado_inicial = controlar_inicializacion_sistema(ruta_db, ruta_sql)
        if estado_inicial in ("ERROR_CRITICO_DURANTE_INICIALIZACION", "FALLO_ESTRUCTURAL_EN_MOTOR_SQL"):
            messagebox.showerror("Error de Infraestructura", "No se pudo verificar o inicializar el repositorio de datos SQLite.")
            raiz.destroy()
            return "FALLO_INICIALIZACION_SISTEMA"

        # Ensamble de la estructura visual modular
        marco_form, entradas = construir_formulario_registro(raiz)
        marco_tabla, tabla = construir_tabla_inventario(raiz)

        # Carga inicial perezosa del inventario existente
        actualizar_vista_tabla(tabla, ruta_db)

        # Enlace del evento reactivo de selección de filas
        tabla.bind("<<TreeviewSelect>>", lambda evt: al_seleccionar_fila(evt, tabla, entradas))

        # =========================================================================
        # DEFINICIÓN DE CALLBACKS OPERACIONALES DEFENSIVOS
        # =========================================================================
        def ejecutar_accion_registrar():
            try:
                nom = entradas["nombre"].get()
                det = entradas["detalle"].get()
                adq = entradas["precio_adquisicion"].get()
                vta = entradas["precio_venta"].get()
                stk = entradas["stock"].get()
                
                status = controlar_registro_producto(ruta_db, nom, det, adq, vta, stk)
                
                if status == "REGISTRO_PROCESADO_EXITOSAMENTE":
                    messagebox.showinfo("Éxito", "Producto registrado correctamente en el inventario.")
                    ejecutar_accion_limpiar()
                    actualizar_vista_tabla(tabla, ruta_db)
                elif status == "ERROR_CAMPO_NOMBRE_VACIO":
                    messagebox.showwarning("Validación", "El campo 'Nombre del Producto' es obligatorio.")
                elif status == "ERROR_FORMATO_NUMERICO_INVALIDO":
                    messagebox.showwarning("Validación", "Los campos económicos y stock deben ser valores numéricos válidos.")
                elif status == "ERROR_VALORES_NEGATIVOS_PROHIBIDOS":
                    messagebox.showwarning("Validación", "No se permiten existencias o precios negativos.")
                else:
                    messagebox.showerror("Error", "La operación fue declinada por el motor de persistencia.")
            except Exception as ex:
                messagebox.showerror("Error Interno", "Anomalía en la acción de registro: {0}".format(ex))

        def ejecutar_accion_actualizar():
            try:
                seleccion = tabla.selection()
                if not seleccion:
                    messagebox.showwarning("Selección Requerida", "Por favor, seleccione un producto de la tabla para modificarlo.")
                    return "MODIFICACION_ABORTADA"
                
                producto_id = seleccion[0]
                nom = entradas["nombre"].get()
                det = entradas["detalle"].get()
                adq = entradas["precio_adquisicion"].get()
                vta = entradas["precio_venta"].get()
                stk = entradas["stock"].get()
                
                status = controlar_actualizacion_producto(ruta_db, producto_id, nom, det, adq, vta, stk)
                
                if status == "EDICION_PROCESADA_EXITOSAMENTE":
                    messagebox.showinfo("Éxito", "Ficha de producto actualizada de forma conforme.")
                    ejecutar_accion_limpiar()
                    actualizar_vista_tabla(tabla, ruta_db)
                elif status == "REGISTRO_NO_ENCONTRADO_O_SIN_CAMBIOS":
                    messagebox.showinfo("Información", "No se detectaron variaciones en los campos o el ID no es válido.")
                elif status == "ERROR_FORMATO_DATOS_EDICION":
                    messagebox.showwarning("Validación", "Compruebe el formato de los datos numéricos editados.")
                elif status == "ERROR_MODIFICACION_VALORES_NEGATIVOS":
                    messagebox.showwarning("Validación", "No se admiten precios ni existencias con valores negativos.")
                else:
                    messagebox.showerror("Error", "No se pudo consolidar la edición en el almacenamiento.")
            except Exception as ex:
                messagebox.showerror("Error Interno", "Anomalía en la acción de edición: {0}".format(ex))

        def ejecutar_accion_eliminar():
            try:
                seleccion = tabla.selection()
                if not seleccion:
                    messagebox.showwarning("Selección Requerida", "Debe seleccionar un ítem de la tabla para darlo de baja.")
                    return "ELIMINACION_ABORTADA"
                
                producto_id = seleccion[0]
                valores_fila = tabla.item(producto_id, "values")
                nombre_producto = valores_fila[1]
                
                confirmacion = messagebox.askyesno(
                    "Confirmar Eliminación", 
                    "¿Está absolutamente seguro de eliminar permanentemente el producto '{0}'?".format(nombre_producto)
                )
                if confirmacion:
                    status = controlar_eliminacion_individual(ruta_db, producto_id)
                    if status == "ELIMINACION_EJECUTADA_CON_EXITO":
                        messagebox.showinfo("Éxito", "El producto ha sido purgado del inventario.")
                        ejecutar_accion_limpiar()
                        actualizar_vista_tabla(tabla, ruta_db)
                    else:
                        messagebox.showerror("Error", "La remoción fue rechazada o el registro ya no existe.")
            except Exception as ex:
                messagebox.showerror("Error Interno", "Anomalía en la acción de baja: {0}".format(ex))

        def ejecutar_accion_limpiar():
            try:
                # Vacía de forma completa los cuadros de entrada de texto
                entradas["nombre"].delete(0, "end")
                entradas["detalle"].delete(0, "end")
                entradas["precio_adquisicion"].delete(0, "end")
                entradas["precio_venta"].delete(0, "end")
                entradas["stock"].delete(0, "end")
                
                # Quita la selección activa de la tabla si existe
                if tabla.selection():
                    tabla.selection_remove(tabla.selection())
                return "CONSOLA_VISUAL_LIMPIA"
            except Exception as ex:
                print("Error al limpiar consola visual: {0}".format(ex))
                return "ERROR_AL_LIMPIAR_CAMPOS"
            
        def ejecutar_filtrar_nombre(termino_busqueda):
            try:
                # 1. Limpieza absoluta de las filas actuales en el Treeview
                for elemento in tabla.get_children():
                    tabla.delete(elemento)
                
                from gui.controlador_gui import controlar_lectura_inventario
                generador_datos = controlar_lectura_inventario(ruta_db)
                
                if generador_datos and not isinstance(generador_datos, str):
                    for item in generador_datos:
                        # Convertimos a minúsculas para una búsqueda insensible a mayúsculas/minúsculas
                        if termino_busqueda.lower() in item[1].lower():
                            id_prod = item[0]
                            nombre = item[1]
                            detalle = item[2] if item[2] else ""
                            costo = "${0:.2f}".format(item[3])
                            venta = "${0:.2f}".format(item[4])
                            beneficio = "${0:.2f}".format(item[5])
                            roi = "{0:.2f}%".format(item[6])
                            stock = item[7]
                            
                            tabla.insert(
                                "", 
                                "end", 
                                iid=str(id_prod), 
                                values=(id_prod, nombre, detalle, costo, venta, beneficio, roi, stock)
                            )
                return "FILTRADO_POR_NOMBRE_COMPLETADO"
            except Exception as ex:
                print("Anomalía al filtrar registros por nombre: {0}".format(ex))
                return "ERROR_AL_FILTRAR"

        def ejecutar_mostrar_todo():
            try:
                actualizar_vista_tabla(tabla, ruta_db)
                return "TABLA_RESTABLECIDA"
            except Exception as ex:
                print("Error al restablecer la rejilla completa: {0}".format(ex))
                return "ERROR_AL_RESTABLECER"

        # Mapeo estructurado de callbacks para la botonera operacional
        diccionario_eventos = {
            "registrar": ejecutar_accion_registrar,
            "actualizar": ejecutar_accion_actualizar,
            "eliminar": ejecutar_accion_eliminar,
            "limpiar": ejecutar_accion_limpiar,
            "filtrar_nombre": ejecutar_filtrar_nombre,
            "mostrar_todo": ejecutar_mostrar_todo
        }

        # Ensamble e inyección de la botonera en la ventana principal
        construir_botonera_acciones(raiz, diccionario_eventos)

        # Ensamble e inyección de la barra de menú superior premium
        construir_menu_superior(raiz, diccionario_eventos)

        # =========================================================================
        # CONFIGURACIÓN DE NAVEGACIÓN POR TECLADO (ENTER Y FLECHAS) - ALTA GAMA MIT
        # =========================================================================
        try:
            # Lista secuencial ordenada para el desplazamiento del foco analítico
            secuencia_focos = [
                entradas["nombre"],
                entradas["detalle"],
                entradas["precio_adquisicion"],
                entradas["precio_venta"],
                entradas["stock"]
            ]

            def mover_foco_teclado(evento, direccion):
                """
                Desplaza de forma segura el foco activo entre los campos del formulario.
                """
                try:
                    foco_actual = raiz.focus_get()
                    if foco_actual in secuencia_focos:
                        indice = secuencia_focos.index(foco_actual)
                        # Aritmética modular para permitir un ciclo infinito continuo entre campos
                        nuevo_indice = (indice + direccion) % len(secuencia_focos)
                        secuencia_focos[nuevo_indice].focus_set()
                except Exception as error_nav:
                    print("Advertencia interceptada en navegación por flechas: {0}".format(error_nav))

            def procesar_tecla_enter(evento):
                """
                Captura la pulsación de la tecla Enter para procesar el registro directo.
                """
                try:
                    ejecutar_accion_registrar()
                except Exception as error_enter:
                    print("Advertencia al procesar registro automático con Enter: {0}".format(error_enter))

            # Enlace dinámico (Binding) de eventos en cada uno de los widgets del formulario
            for widget_campo in secuencia_focos:
                widget_campo.bind("<Down>", lambda evt: mover_foco_teclado(evt, 1))
                widget_campo.bind("<Up>", lambda evt: mover_foco_teclado(evt, -1))
                widget_campo.bind("<Return>", procesar_tecla_enter)

        except Exception as error_config_teclado:
            print("Anomalía al inicializar los atajos de teclado defensivos: {0}".format(error_config_teclado))

        # Lanzamiento controlado del bucle del entorno gráfico
        raiz.mainloop()
        return "ENTORNO_GRAFICO_FINALIZADO_CON_CONFORMIDAD"

    except Exception as e:
        print("Colapso crítico interceptado en el bucle principal de la GUI: {0}".format(e))
        return "ERROR_CRITICO_EN_HILO_GRAFICO"

# Bloque de ejecución autónomo para probar la independencia activa del módulo
if __name__ == "__main__":
    dir_actual = os.path.dirname(os.path.abspath(__file__))
    dir_raiz = os.path.dirname(dir_actual)
    
    # Definición de rutas relativas para el banco de pruebas aislado
    banco_pruebas_db = os.path.join(dir_raiz, "datos.db")
    banco_pruebas_sql = os.path.join(dir_raiz, "datos.sql")
    
    lanzar_interfaz_grafica(banco_pruebas_db, banco_pruebas_sql)