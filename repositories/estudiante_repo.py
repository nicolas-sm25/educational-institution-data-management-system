from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, joinedload, selectinload
from database.models.models import Estudiante, Programa, Pago


class EstudianteRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self):
        return select(Estudiante).options(
            joinedload(Estudiante.programa),
            selectinload(Estudiante.pagos),
        )

    def get_all(
        self,
        filtro_texto: str = "",
        estado: str = "Todos",
        programa_id: Optional[int] = None,
        semestre: Optional[int] = None,
        estado_pago: str = "Todos",
    ) -> List[Estudiante]:
        stmt = self._base_query().order_by(Estudiante.nombre_completo)

        if estado and estado != "Todos":
            stmt = stmt.where(Estudiante.estado == estado)
        if programa_id is not None:
            stmt = stmt.where(Estudiante.programa_id == programa_id)
        if semestre is not None:
            stmt = stmt.where(Estudiante.semestre_actual == semestre)

        if filtro_texto.strip():
            patron = f"%{filtro_texto.strip()}%"
            stmt = stmt.where(
                or_(
                    Estudiante.nombre_completo.ilike(patron),
                    Estudiante.cedula.ilike(patron),
                    Estudiante.codigo_estudiante.ilike(patron),
                )
            )

        resultados = list(self.db.scalars(stmt).all())

        if estado_pago == "Pago Completo":
            resultados = [e for e in resultados if e.restante == 0]
        elif estado_pago == "Pago Incompleto":
            resultados = [e for e in resultados if e.restante > 0]

        return resultados

    def get_by_id(self, estudiante_id: int) -> Optional[Estudiante]:
        stmt = self._base_query().where(Estudiante.id == estudiante_id)
        return self.db.scalar(stmt)

    def get_candidatos_grado(self, programa_id: int, semestre: int) -> List[Estudiante]:
        stmt = (
            self._base_query()
            .where(
                Estudiante.programa_id == programa_id,
                Estudiante.semestre_actual == semestre,
                Estudiante.estado.in_(["Activo", "Atrasado"]),
            )
            .order_by(Estudiante.nombre_completo)
        )
        return list(self.db.scalars(stmt).all())

    def generar_codigo_estudiante(self, programa_id: int) -> str:
        programa = self.db.get(Programa, programa_id)
        sigla = programa.codigo_corto if programa else "GEN"
        anio = datetime.now().year
        prefijo = f"{anio}-{sigla}-"

        stmt = (
            select(Estudiante.codigo_estudiante)
            .where(Estudiante.codigo_estudiante.like(f"{prefijo}%"))
            .order_by(Estudiante.id.desc())
        )
        ultimo_codigo = self.db.scalar(stmt)

        if ultimo_codigo:
            try:
                consecutivo = int(ultimo_codigo.split("-")[-1]) + 1
            except ValueError:
                consecutivo = self.db.query(Estudiante).count() + 1
        else:
            consecutivo = 1

        return f"{prefijo}{consecutivo:03d}"

    def create(
        self,
        cedula: str,
        nombre_completo: str,
        correo: str,
        telefono: str,
        programa_id: int,
        semestre_actual: int = 1,
        abono_inicial: float = 0.0,
    ) -> Estudiante:
        codigo = self.generar_codigo_estudiante(programa_id)
        estudiante = Estudiante(
            codigo_estudiante=codigo,
            cedula=cedula.strip(),
            nombre_completo=nombre_completo.strip(),
            correo=correo.strip(),
            telefono=telefono.strip(),
            programa_id=programa_id,
            semestre_actual=semestre_actual,
            estado="Activo",
            semestres_atraso=0,
        )
        self.db.add(estudiante)
        self.db.flush()

        if abono_inicial > 0:
            self.db.add(
                Pago(
                    estudiante_id=estudiante.id,
                    monto=abono_inicial,
                    observacion="Abono inicial de matrícula",
                )
            )

        self.db.commit()
        return self.get_by_id(estudiante.id)  # type: ignore

    def update(self, estudiante_id: int, **kwargs) -> Optional[Estudiante]:
        estudiante = self.get_by_id(estudiante_id)
        if not estudiante:
            return None
        for key, value in kwargs.items():
            if hasattr(estudiante, key) and value is not None:
                setattr(estudiante, key, value)
        if estudiante.estado == "Egresado" and estudiante.fecha_graduacion is None:
            estudiante.fecha_graduacion = datetime.now()
        self.db.commit()
        return self.get_by_id(estudiante_id)

    def registrar_pago(
        self, estudiante_id: int, monto: float, observacion: str = "Abono a semestre"
    ) -> Optional[Pago]:
        estudiante = self.get_by_id(estudiante_id)
        if not estudiante or monto <= 0:
            return None
        pago = Pago(
            estudiante_id=estudiante_id,
            monto=monto,
            observacion=observacion.strip(),
        )
        self.db.add(pago)
        self.db.commit()
        self.db.refresh(pago)
        return pago

    def delete(self, estudiante_id: int) -> bool:
        estudiante = self.get_by_id(estudiante_id)
        if not estudiante:
            return False
        self.db.delete(estudiante)
        self.db.commit()
        return True
