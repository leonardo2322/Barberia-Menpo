from datetime import datetime
from db.tabla_base import TableBase
from sqlmodel import Field
from typing import Optional

class Cliente(TableBase, table=True):
    nombre: str = Field(nullable=False)
    telefono: str = Field(nullable=False, unique=True)
    email: Optional[str] = Field(default=None, nullable=True)
    fecha_creacion: datetime = Field(default_factory=datetime.now)
    fecha_modificacion: datetime = Field(default_factory=datetime.now)

