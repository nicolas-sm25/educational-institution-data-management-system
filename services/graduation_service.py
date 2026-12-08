import csv
import json
import os
from datetime import datetime
from typing import List, Dict, Tuple, Any
from sqlalchemy.orm import Session
from database.connection import get_base_dir
from database.models.models import Estudiante
from repositories.estudiante_repo import EstudianteRepository
from repositories.programa_repo import ProgramaRepository


class GraduacionService:
    def __init__(self, db: Session):
        self.db = db
        self.estudiante_repo = EstudianteRepository(db)
        self.programa_repo = ProgramaRepository(db)

    def obtener_candidatos_cohorte(self, programa_id: int) -> List[Estudiante]:
        """Obtiene los estudiantes en el último semestre del programa elegido."""
        programa = self.programa_repo.get_by_id(programa_id)
        if not programa:
            return []
        return self.estudiante_repo.get_candidatos_grado(
            programa_id=programa.id,
            semestre=programa.duracion_semestres,
        )

    def procesar_graduacion(
        self,
        programa_id: int,
        ids_graduados: List[int],
        ids_atrasados: List[int],
    ) -> Dict[str, Any]:
        """
        Marca graduados como 'Egresado', incrementa atraso en los desmarcados
        y exporta los datos de diplomas a CSV y JSON.
        """
        programa = self.programa_repo.get_by_id(programa_id)
        if not programa:
            raise ValueError("El programa técnico seleccionado no existe.")

        graduados_objs: List[Estudiante] = []

        for est_id in ids_graduados:
            est = self.estudiante_repo.get_by_id(est_id)
            if est:
                est.estado = "Egresado"
                graduados_objs.append(est)

        for est_id in ids_atrasados:
            est = self.estudiante_repo.get_by_id(est_id)
            if est:
                est.estado = "Atrasado"
                est.semestres_atraso += 1

        self.db.commit()

        rutas_exportacion = ("", "")
        if graduados_objs:
            rutas_exportacion = self._exportar_diplomas(programa.nombre, graduados_objs)

        return {
            "total_graduados": len(graduados_objs),
            "total_atrasados": len(ids_atrasados),
            "ruta_csv": rutas_exportacion[0],
            "ruta_json": rutas_exportacion[1],
        }

    def _exportar_diplomas(
        self, nombre_programa: str, graduados: List[Estudiante]
    ) -> Tuple[str, str]:
        export_dir = os.path.join(get_base_dir(), "exports")
        os.makedirs(export_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sigla = graduados[0].programa.codigo_corto if graduados[0].programa else "PROG"
        base_filename = f"graduados_{sigla}_{timestamp}"

        ruta_csv = os.path.join(export_dir, f"{base_filename}.csv")
        ruta_json = os.path.join(export_dir, f"{base_filename}.json")

        registros = [
            {
                "codigo_estudiante": est.codigo_estudiante,
                "cedula": est.cedula,
                "nombre_completo": est.nombre_completo,
                "correo": est.correo,
                "telefono": est.telefono,
                "programa_tecnico": nombre_programa,
                "fecha_grado": datetime.now().strftime("%Y-%m-%d"),
                "paz_y_salvo": "SI" if est.restante == 0 else f"PENDIENTE (${est.restante:,.0f})",
            }
            for est in graduados
        ]

        # Exportar CSV compatible con Excel (UTF-8 BOM)
        with open(ruta_csv, mode="w", newline="", encoding="utf-8-sig") as f_csv:
            writer = csv.DictWriter(f_csv, fieldnames=list(registros[0].keys()), delimiter=";")
            writer.writeheader()
            writer.writerows(registros)

        # Exportar JSON estructurado
        with open(ruta_json, mode="w", encoding="utf-8") as f_json:
            json.dump(
                {
                    "programa": nombre_programa,
                    "fecha_generacion": datetime.now().isoformat(),
                    "cantidad_egresados": len(registros),
                    "egresados": registros,
                },
                f_json,
                indent=4,
                ensure_ascii=False,
            )

        return ruta_csv, ruta_json