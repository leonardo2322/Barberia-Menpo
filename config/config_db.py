import os
from pathlib import Path
try:
    from dotenv import load_dotenv
    BASE_DIR = Path(__file__).resolve().parent.parent
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        load_dotenv(env_file)
except ImportError:
    pass

class DBConfig:
    """Configuración centralizada para la conexión a PostgreSQL / SQLite"""
    DB_ENGINE = os.getenv("DB_ENGINE", "postgresql").lower()
    
    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "barberia_menpo")
    
    ALLOW_SQLITE_FALLBACK = os.getenv("ALLOW_SQLITE_FALLBACK", "true").lower() in ("true", "1", "yes")
    SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "test.db")
    
    SUPERUSER_NAME = os.getenv("SUPERUSER_NAME", "admin")
    SUPERUSER_PASSWORD = os.getenv("SUPERUSER_PASSWORD", "admin123")

    @classmethod
    def get_database_url(cls, force_sqlite: bool = False) -> str:
        """Construye y retorna la URL de conexión a la base de datos"""
        if not force_sqlite and cls.DB_ENGINE == "postgresql":
            user = cls.POSTGRES_USER
            password = cls.POSTGRES_PASSWORD
            host = cls.POSTGRES_HOST
            port = cls.POSTGRES_PORT
            db = cls.POSTGRES_DB
            return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
        else:
            return f"sqlite:///./{cls.SQLITE_DB_PATH}"
