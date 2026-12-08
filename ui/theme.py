import os
import sys

# Paleta institucional ESAT
COLORS = {
    "navy": "#0E294B",          # Barra lateral y títulos principales
    "navy_hover": "#183D6B",    # Hover botones barra lateral
    "green": "#2E5E3E",         # Botones primarios, paz y salvo, graduados
    "green_hover": "#234930",
    "orange": "#D47422",        # Alertas, saldos pendientes, acentos
    "orange_hover": "#B56019",
    "white": "#FFFFFF",         # Tarjetas y contenedores
    "bg_light": "#F4F6F9",      # Fondo área de trabajo
    "border": "#DCE1E7",        # Bordes suaves
    "text_dark": "#1A202C",     # Texto principal
    "text_muted": "#64748B",    # Texto secundario
    "danger": "#C53030",        # Eliminar
    "danger_hover": "#9B2C2C",
}


def resource_path(relative_path: str) -> str:
    """Resuelve rutas de assets en desarrollo y dentro del ejecutable PyInstaller."""
    base_path = getattr(sys, "_MEIPASS", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    return os.path.join(base_path, relative_path)