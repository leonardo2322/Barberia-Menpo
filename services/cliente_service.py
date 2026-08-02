from sqlmodel import select, func
from db.init_db import get_session
from models.clientes import Cliente

class ClienteService:
    def create(self, nombre: str, telefono: str, email: str = None) -> Cliente:
        with get_session() as session:
            if session.exec(select(Cliente).where(Cliente.telefono == telefono)).first():
                raise ValueError("Ya existe un cliente con ese teléfono")
            cliente = Cliente(nombre=nombre, telefono=telefono, email=email)
            session.add(cliente)
            session.commit()
            session.refresh(cliente)
            session.expunge(cliente)
            return cliente

    def get_all(self, offset=0, limit=20):
        with get_session() as session:
            results = session.exec(select(Cliente).offset(offset).limit(limit)).all()
            for r in results:
                session.expunge(r)
            return results

    def count(self) -> int:
        with get_session() as session:
            return session.exec(select(func.count()).select_from(Cliente)).one()

    def get_by_id(self, id: int):
        with get_session() as session:
            result = session.exec(select(Cliente).where(Cliente.id == id)).first()
            if result:
                session.expunge(result)
            return result

    def delete(self, id: int):
        with get_session() as session:
            cliente = session.exec(select(Cliente).where(Cliente.id == id)).first()
            if not cliente:
                raise ValueError("Cliente no encontrado")
            session.delete(cliente)
            session.commit()
            return {"success": True}
        
    def update(self, instancia, nuevos_valores: dict):
        with get_session() as session:
            cliente = session.merge(instancia)
            for k, v in nuevos_valores.items():
                if hasattr(cliente, k):
                    setattr(cliente, k, v)
            session.commit()
            session.refresh(cliente)
            return True
        