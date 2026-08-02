from datetime import datetime
from db.tabla_base import TableBase
from sqlmodel import Field

class Pago(TableBase, table=True):
    cita_id: int = Field(foreign_key="cita.id")
    monto: int = Field(nullable=False, ge=0)
    fecha_pago: datetime = Field(default_factory=datetime.now)
    metodo: str = Field(default="efectivo") 