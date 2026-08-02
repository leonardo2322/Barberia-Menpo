from pydantic import BaseModel, Field, field_validator
from PIL import Image, UnidentifiedImageError
from pathlib import Path

class Producto_validador(BaseModel):
    id: int = Field(..., gt=0, description="Identificador único del producto")
    titulo: str = Field(..., max_length=200, description="Título del producto")
    imagen: str = Field(..., description="Ruta de la imagen del producto")
    precio: float = Field(..., gt=0, description="Precio del producto en USD")
    quantity: int = Field(..., ge=0, description="Cantidad en stock")
    detalles: str = Field(..., max_length=500, description="Descripción detallada del producto")
    disponible: bool = Field(..., description="Indica si el producto está disponible para la venta")

    @field_validator('imagen')
    @classmethod
    def analizar_ruta_imagen(cls, image: str) -> str:
        # ✅ permitir rutas relativas JS como "./assets/img/res.jpg"
        if image.startswith("./") or image.startswith("../"):
            return image  # ✅ ruta relativa válida para el archivo JS

        # ✅ solo validar si es ruta absoluta real
        ruta = Path(image)
        if ruta.is_file():
            try:
                with Image.open(ruta) as img:
                    img.verify()
                return image
            except (IOError, SyntaxError, UnidentifiedImageError):
                raise ValueError(f"La ruta no es una imagen válida: {image}")

        # ✅ si no existe como archivo ni es relativa, solo validar extensión
        extensiones_validas = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
        if ruta.suffix.lower() in extensiones_validas:
            return image  # ✅ aceptar si tiene extensión de imagen válida

        raise ValueError(f"La imagen debe tener una extensión válida (.jpg, .png, .webp): {image}")

    @field_validator('disponible')
    @classmethod
    def verificar_disponibilidad(cls, valor, info):
        if info.data.get('quantity', 1) == 0 and valor:
            raise ValueError("No puede estar disponible si no hay stock")
        return valor
    
from pydantic import field_validator

@field_validator('precio')
@classmethod
def validar_precio(cls, v):
    if v < 0:
        raise ValueError("El precio no puede ser negativo")
    if v > 10_000_000:  # límite razonable para un restaurante
        raise ValueError("El precio parece demasiado alto, verifique")
    return v