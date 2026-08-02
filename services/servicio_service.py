from sqlmodel import select, func
from db.init_db import get_session
from models.tipo_servicio import Servicios

class ServicioService:
    def get_all(self, offset=0, limit=20):
        with get_session() as session:
            results = session.exec(
                select(Servicios)
                .offset(offset)
                .limit(limit)
            ).all()
            for r in results:
                session.expunge(r)
            return results

    def count(self) -> int:
        with get_session() as session:
            return session.exec(
                select(func.count()).select_from(Servicios)
            ).one()

    def create(self, nombre_servicio: str, precio: int, tiempo_estimado: int = 30, disponible: bool = True):
        with get_session() as session:
            servicio = Servicios(
                nombre_servicio=nombre_servicio,
                precio=precio,
                tiempo_estimado=tiempo_estimado,
                disponible=disponible
            )
            session.add(servicio)
            session.commit()
            session.refresh(servicio)
            session.expunge(servicio)
            return servicio

    def get_by_id(self, id: int):
        with get_session() as session:
            result = session.exec(
                select(Servicios).where(Servicios.id == id)
            ).first()
            if result:
                session.expunge(result)
            return result

    def update(self, instancia, nuevos_valores: dict):
        with get_session() as session:
            servicio = session.merge(instancia)
            for k, v in nuevos_valores.items():
                if hasattr(servicio, k):
                    if k in ("precio", "tiempo_estimado") and v is not None:
                        v = int(v)
                    elif k == "disponible":
                        v = bool(v) if not isinstance(v, str) else v.lower() in ("true", "1", "si", "sí")
                    setattr(servicio, k, v)
            session.commit()
            session.refresh(servicio)
            return True

    def delete(self, id: int):
        with get_session() as session:
            servicio = session.exec(
                select(Servicios).where(Servicios.id == id)
            ).first()
            if not servicio:
                raise ValueError("Servicio no encontrado")
            session.delete(servicio)
            session.commit()
            return {"success": True}

    def get_estadisticas_barberos(self, periodo: str = "semana", barbero_id: int = None):
        from datetime import date, timedelta
        from models.citas import Cita
        from models.barberos import Barbero
        from models.pagos import Pago

        hoy = date.today()
        if periodo == "dia":
            desde = hoy
        elif periodo == "mes":
            desde = hoy - timedelta(days=30)
        elif periodo == "año":
            desde = hoy - timedelta(days=365)
        else:
            desde = hoy - timedelta(days=7)

        with get_session() as session:
            stmt_b = select(Barbero)
            if barbero_id:
                stmt_b = stmt_b.where(Barbero.id == barbero_id)
            barberos = session.exec(stmt_b).all()

            resumen_barberos = []
            for b in barberos:
                q_citas = select(func.count(Cita.id)).where(
                    Cita.barbero_id == b.id,
                    func.date(Cita.fecha_hora) >= desde
                )
                citas_count = session.exec(q_citas).one() or 0

                q_dia = select(func.sum(Pago.monto)).join(Cita, Pago.cita_id == Cita.id).where(
                    Cita.barbero_id == b.id, func.date(Pago.fecha_pago) == hoy
                )
                q_sem = select(func.sum(Pago.monto)).join(Cita, Pago.cita_id == Cita.id).where(
                    Cita.barbero_id == b.id, func.date(Pago.fecha_pago) >= hoy - timedelta(days=7)
                )
                q_mes = select(func.sum(Pago.monto)).join(Cita, Pago.cita_id == Cita.id).where(
                    Cita.barbero_id == b.id, func.date(Pago.fecha_pago) >= hoy - timedelta(days=30)
                )
                q_año = select(func.sum(Pago.monto)).join(Cita, Pago.cita_id == Cita.id).where(
                    Cita.barbero_id == b.id, func.date(Pago.fecha_pago) >= hoy - timedelta(days=365)
                )

                tot_dia = session.exec(q_dia).one() or 0
                tot_sem = session.exec(q_sem).one() or 0
                tot_mes = session.exec(q_mes).one() or 0
                tot_año = session.exec(q_año).one() or 0

                num_dias = 1 if periodo == "dia" else (7 if periodo == "semana" else (30 if periodo == "mes" else 365))
                cortes_por_dia = round(citas_count / num_dias, 1)

                resumen_barberos.append({
                    "barbero_id": b.id,
                    "barbero_nombre": b.nombre,
                    "citas_atendidas": citas_count,
                    "cortes_por_dia": cortes_por_dia,
                    "total_dia": tot_dia,
                    "total_semana": tot_sem,
                    "total_mes": tot_mes,
                    "total_año": tot_año,
                })

            stmt_agrupado = (
                select(
                    Barbero.id.label("barbero_id"),
                    Barbero.nombre.label("barbero_nombre"),
                    Servicios.id.label("servicio_id"),
                    Servicios.nombre_servicio.label("servicio_nombre"),
                    func.count(Cita.id).label("veces"),
                    func.coalesce(func.sum(Pago.monto), func.count(Cita.id) * Servicios.precio).label("total_dinero")
                )
                .join(Cita, Cita.servicio_id == Servicios.id)
                .join(Barbero, Cita.barbero_id == Barbero.id)
                .outerjoin(Pago, Pago.cita_id == Cita.id)
                .where(func.date(Cita.fecha_hora) >= desde)
            )
            if barbero_id:
                stmt_agrupado = stmt_agrupado.where(Barbero.id == barbero_id)

            stmt_agrupado = stmt_agrupado.group_by(
                Barbero.id, Barbero.nombre, Servicios.id, Servicios.nombre_servicio, Servicios.precio
            ).order_by(func.count(Cita.id).desc())

            filas_agrupadas = session.exec(stmt_agrupado).all()

            servicios_agrupados = [
                {
                    "barbero_id": r.barbero_id,
                    "barbero_nombre": r.barbero_nombre,
                    "servicio_id": r.servicio_id,
                    "servicio_nombre": r.servicio_nombre,
                    "veces": r.veces,
                    "total_dinero": r.total_dinero
                }
                for r in filas_agrupadas
            ]

            return {
                "resumen_barberos": resumen_barberos,
                "servicios_agrupados": servicios_agrupados
            }