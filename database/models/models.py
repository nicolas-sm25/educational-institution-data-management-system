from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from database.connection import Base


class Programa(Base):
    __tablename__ = "programas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(120), unique=True, nullable=False)
    codigo_corto = Column(String(10), unique=True, nullable=False)
    duracion_semestres = Column(Integer, nullable=False, default=3)
    costo_semestre = Column(Float, nullable=False)
    activo = Column(Boolean, default=True)

    estudiantes = relationship("Estudiante", back_populates="programa")


class Estudiante(Base):
    __tablename__ = "estudiantes"

    id = Column(Integer, primary_key=True, index=True)
    codigo_estudiante = Column(String(25), unique=True, nullable=False, index=True)
    cedula = Column(String(20), unique=True, nullable=False, index=True)
    nombre_completo = Column(String(150), nullable=False)
    correo = Column(String(120), nullable=False)
    telefono = Column(String(25), nullable=False)
    semestre_actual = Column(Integer, nullable=False, default=1)
    estado = Column(String(20), nullable=False, default="Activo")
    semestres_atraso = Column(Integer, nullable=False, default=0)
    fecha_registro = Column(DateTime, default=datetime.now)
    fecha_graduacion = Column(DateTime, nullable=True)

    programa_id = Column(Integer, ForeignKey("programas.id"), nullable=False)
    programa = relationship("Programa", back_populates="estudiantes")
    pagos = relationship("Pago", back_populates="estudiante", cascade="all, delete-orphan")

    @property
    def total_pagado(self) -> float:
        return sum(p.monto for p in self.pagos)

    @property
    def restante(self) -> float:
        if not self.programa:
            return 0.0
        return max(0.0, self.programa.costo_semestre - self.total_pagado)


class Pago(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    estudiante_id = Column(Integer, ForeignKey("estudiantes.id"), nullable=False)
    monto = Column(Float, nullable=False)
    fecha_pago = Column(DateTime, default=datetime.now)
    observacion = Column(String(200), default="Abono matrícula / semestre")

    estudiante = relationship("Estudiante", back_populates="pagos")


class Docente(Base):
    __tablename__ = "docentes"

    id = Column(Integer, primary_key=True, index=True)
    cedula = Column(String(20), unique=True, nullable=False, index=True)
    nombre_completo = Column(String(150), nullable=False)
    correo = Column(String(120), nullable=False)
    telefono = Column(String(25), nullable=False)
    especialidad = Column(String(100), nullable=False)
    pagado = Column(Boolean, nullable=False, default=False)
    activo = Column(Boolean, default=True)


class Administrativo(Base):
    __tablename__ = "administrativos"

    id = Column(Integer, primary_key=True, index=True)
    cedula = Column(String(20), unique=True, nullable=False, index=True)
    nombre_completo = Column(String(150), nullable=False)
    correo = Column(String(120), nullable=False)
    telefono = Column(String(25), nullable=False)
    cargo = Column(String(100), nullable=False)
    pagado = Column(Boolean, nullable=False, default=False)
    activo = Column(Boolean, default=True)
