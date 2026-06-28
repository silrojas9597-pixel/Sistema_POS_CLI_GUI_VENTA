"""
Módulo: estilos.py (Dentro de pos_gui/)
Descripción: Centralización inmutable de la apariencia estética del entorno GUI.
             Define paletas de colores, fuentes tipográficas y dimensiones
             geométricas para garantizar la homogeneidad visual del sistema.
Licencia: MIT
"""

# ==============================================================================
# PALETA CROMÁTICA PROFESIONAL (Estilo Oscuro con Acentos de Alta Visibilidad)
# ==============================================================================
# Tonos de fondo para pantallas y paneles táctiles
COLOR_FONDO_PRINCIPAL = "#121212"   # Antracita profundo para el fondo general de la app
COLOR_FONDO_PANEL     = "#1E1E1E"   # Gris sobrio para tarjetas, secciones y barras laterales
COLOR_FONDO_INPUT     = "#2A2A2A"   # Gris medio óptimo para cajas de texto navegables

# Tipografía y Contraste de Texto
COLOR_TEXTO_BLANCO    = "#FFFFFF"   # Texto de máxima relevancia (Títulos, Precios)
COLOR_TEXTO_MUTADO    = "#A0A0A0"   # Gris claro para descripciones o etiquetas secundarias

# Colores de Estado Operacional y Acentos Corporativos
COLOR_PRIMARIO        = "#2ECC71"   # Verde Esmeralda (Identidad del Sistema / Confirmación)
COLOR_BOTON_HOVER     = "#27AE60"   # Verde oscuro para la transición interactiva del mouse
COLOR_ALERTA          = "#E74C3C"   # Rojo para cancelaciones, bajas lógicas o advertencias
COLOR_BORDES          = "#333333"   # Gris oscuro industrial para grillas y divisiones nítidas

# ==============================================================================
# CONFIGURACIÓN TIPOGRÁFICA ESTÁNDAR (Compatibilidad Nativa Multiplataforma)
# ==============================================================================
FUENTE_TITULO       = ("Segoe UI", 16, "bold")
FUENTE_SUB_TITULO   = ("Segoe UI", 12, "bold")
FUENTE_TEXTO        = ("Segoe UI", 10, "normal")
FUENTE_DIGITAL      = ("Consolas", 24, "bold")  # Marcador gigante para el Total de la Caja

# ==============================================================================
# DIMENSIONES GEOMÉTRICAS Y MÁRGENES DE CONTROL
# ==============================================================================
VENTANA_ANCHO       = 1200
VENTANA_ALTO        = 700

# Configuraciones de empaquetado (Padding) para mantener la simetría visual
PAD_EXTERNO         = 15
PAD_INTERNO         = 8