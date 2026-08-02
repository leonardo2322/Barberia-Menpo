import logging
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime
from sqlmodel import SQLModel, create_engine, Session, select, func, text
from config.config_db import DBConfig
from models.model import Usuario
from models.tipo_servicio import Servicios
from models.clientes import Cliente
from models.barberos import Barbero
from models.citas import Cita
from models.pagos import Pago
from utils.security import hash_password

logger = logging.getLogger(__name__)

def limpiar_log_si_es_grande(max_mb: int = 5):
    log = Path("errores.log")
    if log.exists():
        try:
            tamanio_mb = log.stat().st_size / (1024 * 1024)
            if tamanio_mb > max_mb:
                log.rename(f"errores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        except Exception:
            pass

def _crear_engine():
    """Crea la conexión a la BD (PostgreSQL con fallback a SQLite)"""
    pg_url = DBConfig.get_database_url(force_sqlite=False)
    if DBConfig.DB_ENGINE == "postgresql":
        try:
            engine = create_engine(
                pg_url,
                echo=False,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20
            )
            # Probar conexión activa
            with engine.connect() as conn:
                pass
            print("[DB] Conectado exitosamente a PostgreSQL")
            return engine
        except Exception as ex:
            # Extraer mensaje de error seguro de codificación
            try:
                err_msg = str(ex)
            except Exception:
                err_msg = repr(ex)
            print(f"[WARN] No se pudo conectar a PostgreSQL (verifique si el servicio esta activo). Respaldo en SQLite.")
            if DBConfig.ALLOW_SQLITE_FALLBACK:
                print("[INFO] Usando SQLite como respaldo (fallback)...")
                sqlite_url = DBConfig.get_database_url(force_sqlite=True)
                return create_engine(sqlite_url, echo=False, connect_args={"check_same_thread": False})
            else:
                raise ex
    else:
        sqlite_url = DBConfig.get_database_url(force_sqlite=True)
        return create_engine(sqlite_url, echo=False, connect_args={"check_same_thread": False})

engine = _crear_engine()

def _migrar_columnas_faltantes():
    """Agrega columnas faltantes (rol, es_admin) si la tabla usuario existía previamente"""
    try:
        with engine.connect() as conn:
            # Intentar agregar columna rol si no existe
            try:
                conn.execute(text("ALTER TABLE usuario ADD COLUMN rol VARCHAR DEFAULT 'admin'"))
                conn.commit()
            except Exception:
                pass
            # Intentar agregar columna es_admin si no existe
            try:
                conn.execute(text("ALTER TABLE usuario ADD COLUMN es_admin BOOLEAN DEFAULT 1"))
                conn.commit()
            except Exception:
                pass
    except Exception:
        pass

def seed_superusuario():
    """Crea el superusuario inicial por defecto si no existe ningún usuario en la base de datos"""
    try:
        with get_session() as session:
            count = session.exec(select(func.count()).select_from(Usuario)).one()
            if count == 0:
                nombre_super = DBConfig.SUPERUSER_NAME
                clave_super = DBConfig.SUPERUSER_PASSWORD
                hashed_pwd = hash_password(clave_super)
                
                super_user = Usuario(
                    nombre=nombre_super,
                    contraseña=hashed_pwd,
                    rol="admin",
                    es_admin=True,
                    fecha_creacion=datetime.now(),
                    fecha_modificacion=datetime.now()
                )
                session.add(super_user)
                session.commit()
                print(f"[SUPERUSER] Superusuario '{nombre_super}' listo para iniciar sesion.")
    except Exception as ex:
        print(f"[WARN] Error verificando superusuario inicial: {ex}")

def create_db_and_tables():
    print("[DB] Creando esquemas y tablas de la base de datos...")
    SQLModel.metadata.create_all(engine)
    _migrar_columnas_faltantes()
    seed_superusuario()

@contextmanager
def get_session():
    session = Session(engine)
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()