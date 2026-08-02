import json
from datetime import datetime
from typing import Dict, Any
from sqlmodel import select
from db.init_db import get_session
from models.clientes import Cliente
from models.barberos import Barbero
from models.tipo_servicio import Servicios
from models.citas import Cita
from models.pagos import Pago

class BackupService:
    def exportar_backup(self, filepath: str) -> Dict[str, Any]:
        """
        Exporta todas las tablas de negocio (Cliente, Barbero, Servicios, Cita, Pago) a un archivo JSON.
        Excluye contraseñas y datos sensibles de usuario.
        """
        with get_session() as session:
            clientes = session.exec(select(Cliente)).all()
            barberos = session.exec(select(Barbero)).all()
            servicios = session.exec(select(Servicios)).all()
            citas = session.exec(select(Cita)).all()
            pagos = session.exec(select(Pago)).all()

            data = {
                "version": 1,
                "fecha_respaldo": datetime.now().isoformat(),
                "clientes": [
                    {
                        "id": c.id,
                        "nombre": c.nombre,
                        "telefono": c.telefono,
                        "email": c.email,
                        "fecha_creacion": c.fecha_creacion.isoformat() if c.fecha_creacion else None,
                    }
                    for c in clientes
                ],
                "barberos": [
                    {
                        "id": b.id,
                        "nombre": b.nombre,
                        "telefono": b.telefono,
                        "activo": b.activo,
                        "fecha_creacion": b.fecha_creacion.isoformat() if b.fecha_creacion else None,
                    }
                    for b in barberos
                ],
                "servicios": [
                    {
                        "id": s.id,
                        "nombre_servicio": s.nombre_servicio,
                        "precio": s.precio,
                        "tiempo_estimado": s.tiempo_estimado,
                        "disponible": s.disponible,
                    }
                    for s in servicios
                ],
                "citas": [
                    {
                        "id": ci.id,
                        "cliente_id": ci.cliente_id,
                        "barbero_id": ci.barbero_id,
                        "servicio_id": ci.servicio_id,
                        "fecha_hora": ci.fecha_hora.isoformat() if ci.fecha_hora else None,
                        "estado": ci.estado,
                        "notas": ci.notas,
                        "fecha_creacion": ci.fecha_creacion.isoformat() if ci.fecha_creacion else None,
                    }
                    for ci in citas
                ],
                "pagos": [
                    {
                        "id": p.id,
                        "cita_id": p.cita_id,
                        "monto": p.monto,
                        "fecha_pago": p.fecha_pago.isoformat() if p.fecha_pago else None,
                        "metodo": p.metodo,
                    }
                    for p in pagos
                ],
            }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return {
            "clientes": len(clientes),
            "barberos": len(barberos),
            "servicios": len(servicios),
            "citas": len(citas),
            "pagos": len(pagos),
        }

    def importar_backup(self, filepath: str) -> Dict[str, Any]:
        """
        Importa los datos desde un archivo JSON reemplazando de forma limpia las tablas actuales
        en un orden seguro respetando Foreign Keys.
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        required_keys = ["version", "clientes", "barberos", "servicios", "citas", "pagos"]
        for k in required_keys:
            if k not in data:
                raise ValueError(f"El archivo de respaldo no es válido. Falta la sección '{k}'.")

        with get_session() as session:
            # 1. Limpieza en orden inverso de Foreign Keys
            pagos_existentes = session.exec(select(Pago)).all()
            for p in pagos_existentes:
                session.delete(p)

            citas_existentes = session.exec(select(Cita)).all()
            for c in citas_existentes:
                session.delete(c)

            clientes_existentes = session.exec(select(Cliente)).all()
            for cl in clientes_existentes:
                session.delete(cl)

            barberos_existentes = session.exec(select(Barbero)).all()
            for b in barberos_existentes:
                session.delete(b)

            servicios_existentes = session.exec(select(Servicios)).all()
            for s in servicios_existentes:
                session.delete(s)

            session.commit()

            # 2. Reinserción en orden de Foreign Keys
            for s_dict in data["servicios"]:
                s = Servicios(
                    id=s_dict["id"],
                    nombre_servicio=s_dict["nombre_servicio"],
                    precio=s_dict["precio"],
                    tiempo_estimado=s_dict.get("tiempo_estimado", 30),
                    disponible=s_dict.get("disponible", True),
                )
                session.add(s)

            for b_dict in data["barberos"]:
                fc = datetime.fromisoformat(b_dict["fecha_creacion"]) if b_dict.get("fecha_creacion") else datetime.now()
                b = Barbero(
                    id=b_dict["id"],
                    nombre=b_dict["nombre"],
                    telefono=b_dict["telefono"],
                    activo=b_dict.get("activo", True),
                    fecha_creacion=fc,
                )
                session.add(b)

            for c_dict in data["clientes"]:
                fc = datetime.fromisoformat(c_dict["fecha_creacion"]) if c_dict.get("fecha_creacion") else datetime.now()
                c = Cliente(
                    id=c_dict["id"],
                    nombre=c_dict["nombre"],
                    telefono=c_dict["telefono"],
                    email=c_dict.get("email"),
                    fecha_creacion=fc,
                )
                session.add(c)

            session.commit()

            for ci_dict in data["citas"]:
                fh = datetime.fromisoformat(ci_dict["fecha_hora"]) if ci_dict.get("fecha_hora") else datetime.now()
                fc = datetime.fromisoformat(ci_dict["fecha_creacion"]) if ci_dict.get("fecha_creacion") else datetime.now()
                ci = Cita(
                    id=ci_dict["id"],
                    cliente_id=ci_dict["cliente_id"],
                    barbero_id=ci_dict["barbero_id"],
                    servicio_id=ci_dict["servicio_id"],
                    fecha_hora=fh,
                    estado=ci_dict.get("estado", "pendiente"),
                    notas=ci_dict.get("notas"),
                    fecha_creacion=fc,
                )
                session.add(ci)

            session.commit()

            for p_dict in data["pagos"]:
                fp = datetime.fromisoformat(p_dict["fecha_pago"]) if p_dict.get("fecha_pago") else datetime.now()
                p = Pago(
                    id=p_dict["id"],
                    cita_id=p_dict["cita_id"],
                    monto=p_dict["monto"],
                    fecha_pago=fp,
                    metodo=p_dict.get("metodo", "efectivo"),
                )
                session.add(p)

            session.commit()

        return {
            "clientes": len(data["clientes"]),
            "barberos": len(data["barberos"]),
            "servicios": len(data["servicios"]),
            "citas": len(data["citas"]),
            "pagos": len(data["pagos"]),
        }
