from datetime import datetime
from db.tabla_base import TableBase
from sqlmodel import Field
from typing import Optional


class Cita(TableBase, table=True):
    cliente_id: int = Field(foreign_key="cliente.id", nullable=False)
    barbero_id: int = Field(foreign_key="barbero.id", nullable=False)
    servicio_id: int = Field(foreign_key="servicios.id", nullable=False)
    fecha_hora: datetime = Field(nullable=False)         # ✅ cuándo es la cita
    estado: str = Field(default="pendiente")             # pendiente/confirmada/cancelada/completada
    notas: Optional[str] = Field(default=None)           # ✅ observaciones del barbero
    fecha_creacion: datetime = Field(default_factory=datetime.now)