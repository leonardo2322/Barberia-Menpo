from datetime import datetime
from sqlmodel import select, func
from db.init_db import get_session
from models.citas import Cita
from models.clientes import Cliente
from models.barberos import Barbero
from models.tipo_servicio import Servicios

class CitaService:
    def create(self, cliente_id: int, barbero_id: int, servicio_id: int,
               fecha_hora: datetime, notas: str = None) -> Cita:
        with get_session() as session:
            cita = Cita(
                cliente_id=cliente_id,
                barbero_id=barbero_id,
                servicio_id=servicio_id,
                fecha_hora=fecha_hora,
                notas=notas
            )
            session.add(cita)
            session.commit()
            session.refresh(cita)
            session.expunge(cita)
            return cita

    def get_by_range(self, desde=None, hasta=None, offset=0, limit=1000):
        with get_session() as session:
            statement = (
                select(Cita, Cliente, Barbero, Servicios)
                .outerjoin(Cliente, Cita.cliente_id == Cliente.id)
                .outerjoin(Barbero, Cita.barbero_id == Barbero.id)
                .outerjoin(Servicios, Cita.servicio_id == Servicios.id)
            )

            if desde and hasta:
                statement = statement.where(
                    func.date(Cita.fecha_hora) >= desde,
                    func.date(Cita.fecha_hora) <= hasta
                )

            statement = statement.order_by(Cita.fecha_hora.asc()).offset(offset).limit(limit)
            rows = session.exec(statement).all()

            resultado = []
            for item in rows:
                cita = item[0]
                cliente = item[1]
                barbero = item[2]
                servicio = item[3]

                cliente_nombre = cliente.nombre if cliente else f"Cliente #{cita.cliente_id}"
                barbero_nombre = barbero.nombre if barbero else f"Barbero #{cita.barbero_id}"
                servicio_nombre = servicio.nombre_servicio if servicio else f"Servicio #{cita.servicio_id}"
                telefono = (cliente.telefono if cliente and cliente.telefono else "-")

                resultado.append((
                    cita.id,                    # [0]
                    cita.cliente_id,            # [1]
                    cita.barbero_id,            # [2]
                    cita.servicio_id,           # [3]
                    cita.fecha_hora,            # [4]
                    cita.estado,                # [5]
                    cita.notas,                 # [6]
                    cliente_nombre,             # [7]
                    barbero_nombre,             # [8]
                    servicio_nombre,            # [9]
                    telefono,                   # [10]
                ))
            return resultado

    def get_all(self, offset=0, limit=1000):
        return self.get_by_range(offset=offset, limit=limit)
    def get_by_id(self, id: int):
        with get_session() as session:
            cita = session.exec(select(Cita).where(Cita.id == id)).first()
            if cita:
                session.expunge(cita)
            return cita

    def update(self, id: int, cliente_id: int, barbero_id: int, servicio_id: int,
               fecha_hora: datetime, notas: str = None) -> Cita:
        with get_session() as session:
            cita = session.exec(select(Cita).where(Cita.id == id)).first()
            if not cita:
                raise ValueError("Cita no encontrada")
            cita.cliente_id = cliente_id
            cita.barbero_id = barbero_id
            cita.servicio_id = servicio_id
            cita.fecha_hora = fecha_hora
            cita.notas = notas
            session.add(cita)
            session.commit()
            session.refresh(cita)
            session.expunge(cita)
            return cita
    def count(self) -> int:
        with get_session() as session:
            return session.exec(select(func.count()).select_from(Cita)).one()

    def cambiar_estado(self, id: int, estado: str):
        with get_session() as session:
            cita = session.exec(select(Cita).where(Cita.id == id)).first()
            if not cita:
                raise ValueError("Cita no encontrada")
            cita.estado = estado
            session.add(cita)
            session.commit()
            return {"success": True}

    def delete(self, id: int):
        with get_session() as session:
            cita = session.exec(select(Cita).where(Cita.id == id)).first()
            if not cita:
                raise ValueError("Cita no encontrada")
            session.delete(cita)
            session.commit()
            return {"success": True}