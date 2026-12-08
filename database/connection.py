import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from database import models

def get_base_dir() -> str:
    """Obtiene la carpeta real del .exe en producción o la raíz en desarrollo."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.argv[0]))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DB_PATH = os.path.join(get_base_dir(), "institucion_beta.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db() -> None:
    """Crea todas las tablas definidas en models.py si no existen."""
    Base.metadata.create_all(bind=engine)