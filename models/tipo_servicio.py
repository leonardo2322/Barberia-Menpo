from db.tabla_base import TableBase
from sqlmodel import Field

class Servicios(TableBase, table=True):
    nombre_servicio: str = Field(index=True, nullable=False,unique=True)
    precio: int = Field(
        nullable=False,
        default=0,
        ge=0,           # ✅ no puede ser negativo
        description="Precio en pesos colombianos (COP)"
    )
    tiempo_estimado: int = Field(
        nullable=False,
        default=30,
        ge=0,           # ✅ no puede ser negativo
        description="Tiempo estimado en minutos"
    )

    disponible: bool = Field(default=True, nullable=False)
