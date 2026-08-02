from datetime import datetime, timedelta, date
from sqlmodel import select, func
from db.init_db import get_session
from models.citas import Cita
from models.pagos import Pago
from models.tipo_servicio import Servicios
from models.barberos import Barbero

class EstadisticaService:


    def ingresos_por_periodo(self, periodo: str = "semana") -> list:
        """
        periodo: 'semana' | 'mes' | 'año'
        Retorna [(etiqueta, total), ...]
        """
        if periodo == "semana":
            return self._ingresos_semana()
        elif periodo == "mes":
            return self._ingresos_mes()
        elif periodo == "año":
            return self._ingresos_año()
        return self._ingresos_semana()

    def _ingresos_semana(self) -> list:
        """Últimos 7 días"""
        with get_session() as session:
            hoy = date.today()
            resultado = []
            dias_es = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
            for i in range(6, -1, -1):
                dia = hoy - timedelta(days=i)
                total = session.exec(
                    select(func.sum(Pago.monto)).where(func.date(Pago.fecha_pago) == dia)
                ).one() or 0
                resultado.append((dias_es[dia.weekday()], total))
            return resultado

    def _ingresos_mes(self) -> list:
        """Últimas 4 semanas del mes actual"""
        with get_session() as session:
            hoy = date.today()
            resultado = []
            for i in range(3, -1, -1):
                inicio = hoy - timedelta(days=(i * 7 + 6))
                fin = hoy - timedelta(days=(i * 7))
                total = session.exec(
                    select(func.sum(Pago.monto))
                    .where(func.date(Pago.fecha_pago) >= inicio)
                    .where(func.date(Pago.fecha_pago) <= fin)
                ).one() or 0
                etiqueta = f"Sem {4 - i}"
                resultado.append((etiqueta, total))
            return resultado

    def _ingresos_año(self) -> list:
        """Últimos 12 meses"""
        with get_session() as session:
            hoy = date.today()
            meses_es = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                        "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
            resultado = []
            for i in range(11, -1, -1):
                mes_fecha = hoy.replace(day=1) - timedelta(days=i * 30)
                año, mes = mes_fecha.year, mes_fecha.month
                total = session.exec(
                    select(func.sum(Pago.monto))
                    .where(func.strftime("%Y-%m", Pago.fecha_pago) == f"{año}-{mes:02d}")
                ).one() or 0
                resultado.append((meses_es[mes - 1], total))
            return resultado

    # ==========================================
    # CITAS POR ESTADO — con filtro de período
    # ==========================================
    def citas_por_estado(self, periodo: str = "semana") -> list:
        desde = self._fecha_inicio_periodo(periodo)
        with get_session() as session:
            citas = session.exec(
                select(Cita).where(func.date(Cita.fecha_hora) >= desde)
            ).all()

            conteo = {}
            for cita in citas:
                estado_normalizado = cita.estado.strip().capitalize()  # ✅ "pendiente" -> "Pendiente"
                conteo[estado_normalizado] = conteo.get(estado_normalizado, 0) + 1

            return list(conteo.items())
    def servicios_mas_solicitados(self, periodo: str = "semana", limite: int = 5) -> list:
        desde = self._fecha_inicio_periodo(periodo)
        with get_session() as session:
            statement = (
                select(Servicios.nombre_servicio, func.count(Cita.id))
                .join(Cita, Cita.servicio_id == Servicios.id)
                .where(func.date(Cita.fecha_hora) >= desde)
                .group_by(Servicios.nombre_servicio)
                .order_by(func.count(Cita.id).desc())
                .limit(limite)
            )
            return session.exec(statement).all()

    def barberos_mas_solicitados(self, periodo: str = "semana", limite: int = 5) -> list:
        desde = self._fecha_inicio_periodo(periodo)
        with get_session() as session:
            statement = (
                select(Barbero.nombre, func.count(Cita.id))
                .join(Cita, Cita.barbero_id == Barbero.id)
                .where(func.date(Cita.fecha_hora) >= desde)
                .group_by(Barbero.nombre)
                .order_by(func.count(Cita.id).desc())
                .limit(limite)
            )
            return session.exec(statement).all()

    def resumen_general(self, periodo: str = "semana") -> dict:
        desde = self._fecha_inicio_periodo(periodo)
        with get_session() as session:
            total_citas = session.exec(
                select(func.count()).select_from(Cita)
                .where(func.date(Cita.fecha_hora) >= desde)
            ).one()
            total_ingresos = session.exec(
                select(func.sum(Pago.monto))
                .where(func.date(Pago.fecha_pago) >= desde)
            ).one() or 0
            total_confirmadas = session.exec(
                select(func.count()).select_from(Cita)
                .where(Cita.estado == "Confirmada")
                .where(func.date(Cita.fecha_hora) >= desde)
            ).one()
            total_canceladas = session.exec(
                select(func.count()).select_from(Cita)
                .where(Cita.estado == "Cancelada")
                .where(func.date(Cita.fecha_hora) >= desde)
            ).one()
            return {
                "total_citas": total_citas,
                "total_ingresos": total_ingresos,
                "total_confirmadas": total_confirmadas,
                "total_canceladas": total_canceladas,
            }

    def ingresos_detallados(self, periodo: str = "semana") -> dict:
        hoy = date.today()
        if periodo == "dia":
            desde = hoy
            desde_prev = hoy - timedelta(days=1)
            hasta_prev = hoy - timedelta(days=1)
        elif periodo == "mes":
            desde = hoy - timedelta(days=30)
            desde_prev = hoy - timedelta(days=60)
            hasta_prev = hoy - timedelta(days=31)
        elif periodo == "año":
            desde = hoy - timedelta(days=365)
            desde_prev = hoy - timedelta(days=730)
            hasta_prev = hoy - timedelta(days=366)
        else:
            desde = hoy - timedelta(days=7)
            desde_prev = hoy - timedelta(days=14)
            hasta_prev = hoy - timedelta(days=8)

        with get_session() as session:
            tot_actual = session.exec(
                select(func.sum(Pago.monto)).where(func.date(Pago.fecha_pago) >= desde)
            ).one() or 0

            tot_anterior = session.exec(
                select(func.sum(Pago.monto))
                .where(func.date(Pago.fecha_pago) >= desde_prev)
                .where(func.date(Pago.fecha_pago) <= hasta_prev)
            ).one() or 0

            if tot_anterior > 0:
                variacion_pct = round(((tot_actual - tot_anterior) / tot_anterior) * 100, 1)
            elif tot_actual > 0:
                variacion_pct = 100.0
            else:
                variacion_pct = 0.0

            metodos = ["efectivo", "transferencia", "tarjeta"]
            por_metodo = {}
            for m in metodos:
                val = session.exec(
                    select(func.sum(Pago.monto))
                    .where(func.date(Pago.fecha_pago) >= desde)
                    .where(Pago.metodo == m)
                ).one() or 0
                por_metodo[m] = val

            return {
                "total_actual": tot_actual,
                "total_anterior": tot_anterior,
                "variacion_pct": variacion_pct,
                "por_metodo": por_metodo
            }

    def clientes_frecuentes(self, periodo: str = "semana", limite: int = 3) -> list:
        desde = self._fecha_inicio_periodo(periodo)

        with get_session() as session:
            from models.clientes import Cliente
            statement = (
                select(
                    Cliente.id,
                    Cliente.nombre,
                    Cliente.telefono,
                    Cliente.fecha_creacion,
                    func.count(Cita.id).label("citas_periodo")
                )
                .join(Cita, Cita.cliente_id == Cliente.id)
                .where(func.date(Cita.fecha_hora) >= desde)
                .group_by(Cliente.id, Cliente.nombre, Cliente.telefono, Cliente.fecha_creacion)
                .order_by(func.count(Cita.id).desc())
                .limit(limite)
            )
            top_clientes = session.exec(statement).all()

            resultado = []
            for row in top_clientes:
                c_id, nombre, tel, f_creacion, count_periodo = row

                # Calcular cuantas semanas distintas ha asistido
                q_semanas = select(func.count(func.distinct(func.strftime("%Y-%W", Cita.fecha_hora)))).where(
                    Cita.cliente_id == c_id,
                    func.date(Cita.fecha_hora) >= desde
                )
                semanas_count = session.exec(q_semanas).one() or 1

                # Calcular cuantos meses distintos ha asistido
                q_meses = select(func.count(func.distinct(func.strftime("%Y-%m", Cita.fecha_hora)))).where(
                    Cita.cliente_id == c_id,
                    func.date(Cita.fecha_hora) >= desde
                )
                meses_count = session.exec(q_meses).one() or 1

                # Calcular total pagado/generado
                q_dinero = select(func.sum(Pago.monto)).join(Cita, Pago.cita_id == Cita.id).where(
                    Cita.cliente_id == c_id,
                    func.date(Cita.fecha_hora) >= desde
                )
                total_dinero = session.exec(q_dinero).one() or 0

                ano_registro = f_creacion.year if f_creacion else datetime.now().year

                resultado.append({
                    "id": c_id,
                    "nombre": nombre,
                    "telefono": tel or "-",
                    "ano_registro": ano_registro,
                    "citas_periodo": count_periodo,
                    "semanas_asistidas": semanas_count,
                    "meses_asistidos": meses_count,
                    "total_dinero": total_dinero,
                })

            return resultado

    def servicios_top_detallados(self, periodo: str = "semana", limite: int = 5) -> list:
        desde = self._fecha_inicio_periodo(periodo)
        with get_session() as session:
            statement = (
                select(
                    Servicios.nombre_servicio,
                    func.count(Cita.id).label("cantidad"),
                    func.coalesce(func.sum(Pago.monto), func.count(Cita.id) * Servicios.precio).label("ingresos")
                )
                .join(Cita, Cita.servicio_id == Servicios.id)
                .outerjoin(Pago, Pago.cita_id == Cita.id)
                .where(func.date(Cita.fecha_hora) >= desde)
                .group_by(Servicios.nombre_servicio, Servicios.precio)
                .order_by(func.count(Cita.id).desc())
                .limit(limite)
            )
            return session.exec(statement).all()

    def _fecha_inicio_periodo(self, periodo: str) -> date:
        hoy = date.today()
        if periodo == "dia":
            return hoy
        elif periodo == "semana":
            return hoy - timedelta(days=7)
        elif periodo == "mes":
            return hoy - timedelta(days=30)
        elif periodo == "año":
            return hoy - timedelta(days=365)
        return hoy - timedelta(days=7)

    # ✅ mantener compatibilidad con nombres viejos si los usas en otro lado
    def ingresos_ultima_semana(self) -> list:
        return self._ingresos_semana()