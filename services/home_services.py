from datetime import datetime, date
from sqlmodel import select, func
from db.init_db import get_session
from models.citas import Cita
from models.clientes import Cliente
from models.barberos import Barbero
from models.pagos import Pago
from models.tipo_servicio import Servicios

class HomeServices:

    def citas_hoy(self) -> int:
        """Total de citas para hoy"""
        with get_session() as session:
            hoy = date.today()
            statement = select(func.count()).select_from(Cita).where(
                func.date(Cita.fecha_hora) == hoy
            )
            return session.exec(statement).one() or 0

    def clientes_hoy(self) -> int:
        """Clientes nuevos hoy"""
        with get_session() as session:
            hoy = date.today()
            statement = select(func.count()).select_from(Cliente).where(
                func.date(Cliente.fecha_creacion) == hoy
            )
            return session.exec(statement).one() or 0

    def barberos_activos(self) -> int:
        """Barberos activos"""
        with get_session() as session:
            statement = select(func.count()).select_from(Barbero).where(
                Barbero.activo == True
            )
            return session.exec(statement).one() or 0

    def ingresos_hoy(self) -> int:
        """Suma de pagos de hoy"""
        with get_session() as session:
            hoy = date.today()
            statement = select(func.sum(Pago.monto)).where(
                func.date(Pago.fecha_pago) == hoy
            )
            resultado = session.exec(statement).one()
            return resultado or 0

    def agenda_hoy(self) -> list:
        """Citas de hoy con datos del cliente, barbero y servicio"""
        with get_session() as session:
            hoy = date.today()
            statement = (
                select(Cita, Cliente, Barbero, Servicios)
                .join(Cliente, Cita.cliente_id == Cliente.id)
                .join(Barbero, Cita.barbero_id == Barbero.id)
                .join(Servicios, Cita.servicio_id == Servicios.id)
                .where(func.date(Cita.fecha_hora) == hoy)
                .order_by(Cita.fecha_hora)
            )
            resultados = session.exec(statement).all()
            return [
                (
                    cita.fecha_hora.strftime("%I:%M %p"),  # hora
                    cliente.nombre,                         # cliente
                    cliente.telefono,                       # telefono
                    servicio.nombre_servicio,               # servicio
                    barbero.nombre,                         # barbero
                    cita.estado                             # estado
                )
                for cita, cliente, barbero, servicio in resultados
            ]

    def actividad_reciente(self) -> list:
        """Últimos 5 eventos recientes"""
        with get_session() as session:
            # ✅ citas recientes
            citas = session.exec(
                select(Cita, Cliente)
                .join(Cliente, Cita.cliente_id == Cliente.id)
                .order_by(Cita.fecha_creacion.desc())
                .limit(3)
            ).all()

            # ✅ pagos recientes
            pagos = session.exec(
                select(Pago, Cliente)
                .join(Cita, Pago.cita_id == Cita.id)
                .join(Cliente, Cita.cliente_id == Cliente.id)
                .order_by(Pago.fecha_pago.desc())
                .limit(2)
            ).all()

            actividad = []

            for cita, cliente in citas:
                diff = datetime.now() - cita.fecha_creacion
                minutos = int(diff.total_seconds() / 60)
                tiempo = f"Hace {minutos} min" if minutos < 60 else f"Hace {minutos // 60} hora(s)"
                actividad.append((
                    tiempo,
                    "Nueva cita agendada",
                    f"{cliente.nombre} - {cita.fecha_hora.strftime('%I:%M %p')}"
                ))

            for pago, cliente in pagos:
                diff = datetime.now() - pago.fecha_pago
                minutos = int(diff.total_seconds() / 60)
                tiempo = f"Hace {minutos} min" if minutos < 60 else f"Hace {minutos // 60} hora(s)"
                actividad.append((
                    tiempo,
                    "Pago registrado",
                    f"{cliente.nombre} pagó $ {pago.monto:,}".replace(",", ".")
                ))

            return actividad