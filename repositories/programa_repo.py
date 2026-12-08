from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.models.models import Programa


class ProgramaRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, solo_activos: bool = False) -> List[Programa]:
        stmt = select(Programa).order_by(Programa.nombre)
        if solo_activos:
            stmt = stmt.where(Programa.activo.is_(True))
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, programa_id: int) -> Optional[Programa]:
        return self.db.get(Programa, programa_id)

    def create(
        self,
        nombre: str,
        codigo_corto: str,
        duracion_semestres: int,
        costo_semestre: float,
    ) -> Programa:
        programa = Programa(
            nombre=nombre.strip(),
            codigo_corto=codigo_corto.strip().upper(),
            duracion_semestres=duracion_semestres,
            costo_semestre=costo_semestre,
            activo=True,
        )
        self.db.add(programa)
        self.db.commit()
        self.db.refresh(programa)
        return programa

    def update(self, programa_id: int, **kwargs) -> Optional[Programa]:
        programa = self.get_by_id(programa_id)
        if not programa:
            return None
        for key, value in kwargs.items():
            if hasattr(programa, key) and value is not None:
                setattr(programa, key, value)
        self.db.commit()
        self.db.refresh(programa)
        return programa

    def delete(self, programa_id: int) -> bool:
        programa = self.get_by_id(programa_id)
        if not programa:
            return False
        self.db.delete(programa)
        self.db.commit()
        return True