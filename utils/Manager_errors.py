import traceback
from enum import Enum
from pathlib import Path
from datetime import datetime

def _obtener_log_path() -> Path:
    try:
        docs = Path.home() / "Documents"
        if not docs.exists():
            docs = Path.home()
        target_dir = docs / "BarberiaMenpo"
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / "errores.log"
    except Exception:
        return Path(__file__).resolve().parent.parent / "errores.log"

LOG_PATH = _obtener_log_path()


class TipoError(Enum):
    BASE_DATOS = "base_datos"
    ARCHIVO = "archivo"
    VALIDACION = "validacion"
    NEGOCIO = "negocio"
    DESCONOCIDO = "desconocido"

class AppError(Exception):
    """Error controlado de la aplicación"""
    def __init__(self, mensaje_usuario: str, tipo: TipoError, error_original: Exception = None):
        self.mensaje_usuario = mensaje_usuario      # lo que ve el cliente
        self.tipo = tipo
        self.error_original = error_original        # el error técnico real
        super().__init__(mensaje_usuario)

class ManejadorErrores:
    
    @staticmethod
    def _log(error: Exception, contexto: str = ""):
        """Escribe el error técnico en errores.log"""
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"""
                    {'='*60}
                    [{ahora}] CONTEXTO: {contexto}
                    TIPO: {type(error).__name__}
                    MENSAJE: {str(error)}
                    TRACEBACK:
                    {traceback.format_exc()}
                    """
        # ✅ siempre en consola para desarrollo
        print(linea)

        # ✅ siempre en archivo para producción
        try:
            with open(LOG_PATH, "a", encoding="utf8") as f:
                f.write(linea)
        except Exception:
            pass  # si no puede escribir el log, no crashea la app

    @staticmethod
    def manejar(error: Exception, contexto: str = "") -> AppError:
        """
        Convierte cualquier error en un AppError con mensaje amigable.
        El error técnico se loguea, el cliente solo ve el mensaje limpio.
        """
        ManejadorErrores._log(error, contexto)

        # errores de BD conocidos
        if "UNIQUE constraint" in str(error):
            return AppError("Este registro ya existe.", TipoError.VALIDACION, error)
        
        if "FOREIGN KEY constraint" in str(error):
            return AppError("No se puede eliminar, tiene registros asociados.", TipoError.BASE_DATOS, error)
        
        if "no such table" in str(error):
            return AppError("Error de base de datos. Contacte soporte.", TipoError.BASE_DATOS, error)

        # errores de archivo
        if "FileNotFoundError" in type(error).__name__:
            return AppError("El archivo no fue encontrado.", TipoError.ARCHIVO, error)
        
        if "PermissionError" in type(error).__name__:
            return AppError("Sin permisos para acceder al archivo.", TipoError.ARCHIVO, error)

        # errores de validación propios
        if isinstance(error, AppError):
            return error  # ya está manejado

        if isinstance(error, ValueError):
            return AppError(str(error), TipoError.NEGOCIO, error)

        # cualquier otro error desconocido
        return AppError("Ocurrió un error inesperado. Intente de nuevo.", TipoError.DESCONOCIDO, error)