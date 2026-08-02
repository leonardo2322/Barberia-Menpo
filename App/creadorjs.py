# ==============================================================================
# ⚠️ MÓDULO LEGADO DESACTIVADO — CREADOR JS / GENERADOR DE PRODUCTOS
# ==============================================================================
# Este archivo pertenecía a un proyecto anterior de catálogo de productos JSON.
# Ha sido comentado y aislado para preservar la arquitectura limpia de la 
# aplicación Barbería Menpo.
# ==============================================================================

"""
from json5 import loads
from pathlib import Path
import shutil

class GeneradorItems:
    def __init__(self, ruta_archivo: str = ""):
        self.ruta_archivo = ruta_archivo
        self.data: list = []

    def copiar_imagen(self, ruta_origen: str, carpeta_destino: str = "assets/img") -> str:
        origen = Path(ruta_origen)
        if not origen.is_file():
            raise FileNotFoundError(f"La imagen no existe: {ruta_origen}")
        destino_dir = Path(self.ruta_archivo).parent / carpeta_destino
        destino_dir.mkdir(parents=True, exist_ok=True)
        destino = destino_dir / origen.name
        shutil.copy2(origen, destino)
        return f"./{carpeta_destino}/{origen.name}"
"""