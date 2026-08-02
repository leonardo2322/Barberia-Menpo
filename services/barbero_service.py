from sqlmodel import select, func
from db.init_db import get_session
from models.barberos import Barbero

class BarberoService:
    def create(self, nombre: str, telefono: str) -> Barbero:
        with get_session() as session:
            if session.exec(select(Barbero).where(Barbero.telefono == telefono)).first():
                raise ValueError("Ya existe un barbero con ese teléfono")
            barbero = Barbero(nombre=nombre, telefono=telefono)
            session.add(barbero)
            session.commit()
            session.refresh(barbero)
            session.expunge(barbero)
            return barbero

    def get_all(self, offset=0, limit=20):
        with get_session() as session:
            results = session.exec(select(Barbero).offset(offset).limit(limit)).all()
            for r in results:
                session.expunge(r)
            return results

    def count(self) -> int:
        with get_session() as session:
            return session.exec(select(func.count()).select_from(Barbero)).one()

    def get_by_id(self, id: int):
        with get_session() as session:
            result = session.exec(select(Barbero).where(Barbero.id == id)).first()
            if result:
                session.expunge(result)
            return result

    def delete(self, id: int):
        with get_session() as session:
            barbero = session.exec(select(Barbero).where(Barbero.id == id)).first()
            if not barbero:
                raise ValueError("Barbero no encontrado")
            session.delete(barbero)
            session.commit()
            return {"success": True}

    def toggleActivo(self, id: int):
        with get_session() as session:
            barbero = session.exec(select(Barbero).where(Barbero.id == id)).first()
            if not barbero:
                raise ValueError("Barbero no encontrado")
            barbero.activo = not barbero.activo
            session.add(barbero)
            session.commit()
            return {"success": True}
        
    def update(self, instancia, nuevos_valores: dict):
        with get_session() as session:
            barbero = session.merge(instancia)
            for k, v in nuevos_valores.items():
                if hasattr(barbero, k):
                    setattr(barbero, k, v)
            session.commit()
            session.refresh(barbero)
            return True