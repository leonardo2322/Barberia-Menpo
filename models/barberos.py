from datetime import datetime
from db.tabla_base import TableBase
from sqlmodel import Field

class Barbero(TableBase, table=True):
    nombre: str = Field(nullable=False)
    telefono: str = Field(nullable=False, unique=True)
    activo: bool = Field(default=True)
    fecha_creacion: datetime = Field(default_factory=datetime.now)
