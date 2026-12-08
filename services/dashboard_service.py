from typing import Dict, Any
from sqlalchemy.orm import Session
from repositories.estudiante_repo import EstudianteRepository
from repositories.persona_repo import PersonaRepository
from database.models.models import Docente, Administrativo


class DashboardService:
    def __init__(self, db: Session):
        self.estudiante_repo = EstudianteRepository(db)
        self.docente_repo = PersonaRepository(db, Docente)
        self.admin_repo = PersonaRepository(db, Administrativo)

    def obtener_resumen(self) -> Dict[str, Any]:
        estudiantes = self.estudiante_repo.get_all()
        activos = [e for e in estudiantes if e.estado == "Activo"]
        egresados = [e for e in estudiantes if e.estado == "Egresado"]
        atrasados = [e for e in estudiantes if e.estado == "Atrasado"]

        candidatos_grado = [
            e
            for e in estudiantes
            if e.estado in ("Activo", "Atrasado")
            and e.programa is not None
            and e.semestre_actual >= e.programa.duracion_semestres
        ]

        cartera_pendiente = sum(
            e.restante for e in estudiantes if e.estado in ("Activo", "Atrasado")
        )

        return {
            "total_activos": len(activos),
            "total_egresados": len(egresados),
            "total_atrasados": len(atrasados),
            "candidatos_grado": len(candidatos_grado),
            "cartera_pendiente": cartera_pendiente,
            "total_docentes": len(self.docente_repo.get_all(solo_activos=True)),
            "total_administrativos": len(self.admin_repo.get_all(solo_activos=True)),
        }