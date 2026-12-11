from typing import List, Optional, Type, Union
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from database.models.models import Docente, Administrativo

PersonaModel = Union[Docente, Administrativo]


class PersonaRepository:
    def __init__(self, db: Session, model: Type[PersonaModel]):
        self.db = db
        self.model = model

    def get_all(self, filtro_texto: str = "", filtro_pago: str = "Todos") -> List[PersonaModel]:
        stmt = select(self.model).order_by(self.model.nombre_completo)

        if filtro_pago == "Pagado":
            stmt = stmt.where(self.model.pagado.is_(True))
        elif filtro_pago == "Pendiente":
            stmt = stmt.where(self.model.pagado.is_(False))

        if filtro_texto.strip():
            patron = f"%{filtro_texto.strip()}%"
            stmt = stmt.where(
                or_(
                    self.model.nombre_completo.ilike(patron),
                    self.model.cedula.ilike(patron),
                )
            )
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, persona_id: int) -> Optional[PersonaModel]:
        return self.db.get(self.model, persona_id)

    def create(self, **kwargs) -> PersonaModel:
        persona = self.model(**kwargs)
        self.db.add(persona)
        self.db.commit()
        self.db.refresh(persona)
        return persona

    def update(self, persona_id: int, **kwargs) -> Optional[PersonaModel]:
        persona = self.get_by_id(persona_id)
        if not persona:
            return None
        for key, value in kwargs.items():
            if hasattr(persona, key) and value is not None:
                setattr(persona, key, value)
        self.db.commit()
        self.db.refresh(persona)
        return persona

    def alternar_pago(self, persona_id: int) -> Optional[PersonaModel]:
        persona = self.get_by_id(persona_id)
        if not persona:
            return None
        persona.pagado = not persona.pagado
        self.db.commit()
        self.db.refresh(persona)
        return persona

    def delete(self, persona_id: int) -> bool:
        persona = self.get_by_id(persona_id)
        if not persona:
            return False
        self.db.delete(persona)
        self.db.commit()
        return True
