from sqlmodel import select, func
from db.init_db import get_session

class Base_Model:
    def __init__(self, model_class):
        self.model = model_class
        # ✅ ya no guardamos sesión permanente

    def get_by_id(self, id: int):
        with get_session() as session:
            statement = select(self.model).where(self.model.id == id)
            result = session.exec(statement).first()
            # ✅ expunge saca el objeto de la sesión para usarlo fuera
            if result:
                session.expunge(result)
            return result

    def exists_by_field(self, field_name: str, value) -> bool:
        with get_session() as session:
            field = getattr(self.model, field_name)
            statement = select(self.model).where(field == value)
            return session.exec(statement).first() is not None

    def create(self, **kwargs):
        with get_session() as session:
            instance = self.model(**kwargs)
            session.add(instance)
            session.commit()
            session.refresh(instance)
            session.expunge(instance)  # ✅ liberar de la sesión
            return instance

    def get_all(self, offset: int = 0, limit: int = 20):
        with get_session() as session:
            statement = select(self.model).offset(offset).limit(limit)
            results = session.exec(statement).all()
            # ✅ expunge para poder usar los objetos fuera de la sesión
            for r in results:
                session.expunge(r)
            return results

    def count(self) -> int:
        with get_session() as session:
            statement = select(func.count()).select_from(self.model)
            return session.exec(statement).one()

    def update(self, instance, **kwargs):
        with get_session() as session:
            # ✅ merge reactiva el objeto en la nueva sesión
            instance = session.merge(instance)
            session.commit()
            session.refresh(instance)
            session.expunge(instance)
            return instance

    def delete(self, instance):
        with get_session() as session:
            instance = session.merge(instance)  # ✅ reactiva en la sesión
            session.delete(instance)
            session.commit()