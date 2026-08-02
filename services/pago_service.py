from datetime import date, datetime
from sqlmodel import select, func
from db.init_db import get_session
from models.pagos import Pago

class PagoService:
    def create(self, cita_id: int, monto: int, metodo: str = "efectivo") -> Pago:
        with get_session() as session:
            pago = Pago(cita_id=cita_id, monto=monto, metodo=metodo)
            session.add(pago)
            session.commit()
            session.refresh(pago)
            session.expunge(pago)
            return pago

    def get_all(self, offset=0, limit=20):
        with get_session() as session:
            results = session.exec(select(Pago).offset(offset).limit(limit)).all()
            for r in results:
                session.expunge(r)
            return results

    def count(self) -> int:
        with get_session() as session:
            return session.exec(select(func.count()).select_from(Pago)).one()
    def total_por_dia(self, dia: date) -> int:
        with get_session() as session:
            statement = select(func.sum(Pago.monto)).where(
                func.date(Pago.fecha_pago) == dia
            )
            return session.exec(statement).one() or 0

    def total_por_mes(self, año: int, mes: int) -> int:
        with get_session() as session:
            statement = select(func.sum(Pago.monto)).where(
                func.strftime("%Y-%m", Pago.fecha_pago) == f"{año}-{mes:02d}"
            )
            return session.exec(statement).one() or 0

    def buscar_por_rango(self, desde: date, hasta: date, offset=0, limit=20):
        with get_session() as session:
            statement = (
                select(Pago)
                .where(func.date(Pago.fecha_pago) >= desde)
                .where(func.date(Pago.fecha_pago) <= hasta)
                .order_by(Pago.fecha_pago.desc())
                .offset(offset)
                .limit(limit)
            )
            results = session.exec(statement).all()
            for r in results:
                session.expunge(r)
            return results
    def get_by_id(self, id: int):
        with get_session() as session:
            pago = session.exec(select(Pago).where(Pago.id == id)).first()
            if pago:
                session.expunge(pago)
            return pago