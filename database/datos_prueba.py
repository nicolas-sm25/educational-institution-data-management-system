from sqlalchemy.orm import Session
from database.models.models import Programa, Estudiante, Pago, Docente, Administrativo

TEST_EMAIL = "sorianomedinanicolas@gmail.com"


def seed_database(db: Session) -> None:
    if db.query(Programa).first():
        return

    prog_sistemas = Programa(
        nombre="Técnico Laboral en Auxiliar de Sistemas",
        codigo_corto="SIS",
        duracion_semestres=3,
        costo_semestre=1200000.0,
    )
    prog_contable = Programa(
        nombre="Técnico Laboral en Auxiliar Contable y Financiero",
        codigo_corto="CON",
        duracion_semestres=3,
        costo_semestre=1100000.0,
    )
    prog_enfermeria = Programa(
        nombre="Técnico Laboral en Auxiliar de Enfermería",
        codigo_corto="ENF",
        duracion_semestres=4,
        costo_semestre=1500000.0,
    )
    db.add_all([prog_sistemas, prog_contable, prog_enfermeria])
    db.flush()

    estudiantes_data = [
        ("2026-SIS-001", "1001234501", "Camila Andrea Rodríguez", TEST_EMAIL, "3001112233", prog_sistemas.id, 3, "Activo", [600000.0, 600000.0]),
        ("2026-SIS-002", "1001234502", "Juan Sebastián Martínez", TEST_EMAIL, "3001112234", prog_sistemas.id, 3, "Activo", [1200000.0]),
        ("2026-SIS-003", "1001234503", "Valentina Gómez Pérez", TEST_EMAIL, "3001112235", prog_sistemas.id, 3, "Activo", [800000.0]),
        ("2026-SIS-004", "1001234504", "Andrés Felipe Torres", TEST_EMAIL, "3001112236", prog_sistemas.id, 1, "Activo", [600000.0]),
        ("2026-CON-001", "1001234505", "Mariana López Castro", TEST_EMAIL, "3001112237", prog_contable.id, 3, "Activo", [1100000.0]),
        ("2026-CON-002", "1001234506", "Santiago Herrera Ruiz", TEST_EMAIL, "3001112238", prog_contable.id, 2, "Activo", [550000.0]),
        ("2026-ENF-001", "1001234507", "Daniela Vargas Mendoza", TEST_EMAIL, "3001112239", prog_enfermeria.id, 4, "Activo", [1500000.0]),
    ]

    for cod, ced, nom, cor, tel, pid, sem, est, abonos in estudiantes_data:
        nuevo_est = Estudiante(
            codigo_estudiante=cod,
            cedula=ced,
            nombre_completo=nom,
            correo=cor,
            telefono=tel,
            programa_id=pid,
            semestre_actual=sem,
            estado=est,
        )
        db.add(nuevo_est)
        db.flush()

        for idx, monto in enumerate(abonos, start=1):
            db.add(
                Pago(
                    estudiante_id=nuevo_est.id,
                    monto=monto,
                    observacion=f"Cuota #{idx} - Matrícula semestre {sem}",
                )
            )

    docentes_data = [
        Docente(cedula="79123456", nombre_completo="Ing. Carlos Eduardo Mendoza", correo=TEST_EMAIL, telefono="3102223344", especialidad="Redes y Desarrollo", pagado=True),
        Docente(cedula="52987654", nombre_completo="Dra. Martha Lucía Ospina", correo=TEST_EMAIL, telefono="3102223345", especialidad="Contabilidad y Tributaria", pagado=False),
    ]
    db.add_all(docentes_data)

    admin_data = [
        Administrativo(cedula="51444555", nombre_completo="Patricia Elena Restrepo", correo=TEST_EMAIL, telefono="3203334455", cargo="Secretaria Académica", pagado=True),
        Administrativo(cedula="80777888", nombre_completo="Jorge Alberto Ramírez", correo=TEST_EMAIL, telefono="3203334456", cargo="Director General", pagado=False),
    ]
    db.add_all(admin_data)

    db.commit()
