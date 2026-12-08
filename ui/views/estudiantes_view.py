import customtkinter as ctk
from tkinter import messagebox
from repositories.estudiante_repo import EstudianteRepository
from repositories.programa_repo import ProgramaRepository
from ui.theme import COLORS


class EstudiantesView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.repo = EstudianteRepository(db)
        self.prog_repo = ProgramaRepository(db)
        self._build_ui()
        self.cargar_datos()

    def _build_ui(self):
        # Encabezado y botón Nuevo
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Estudiantes y Cartera",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="+ Nuevo Estudiante",
            fg_color=COLORS["green"],
            hover_color=COLORS["green_hover"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.abrir_formulario(),
        ).pack(side="right")

        # Barra de búsqueda y filtro
        filter_bar = ctk.CTkFrame(self, fg_color=COLORS["white"], corner_radius=10)
        filter_bar.pack(fill="x", pady=(0, 12))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.cargar_datos())

        ctk.CTkEntry(
            filter_bar,
            placeholder_text="Buscar por nombre, cédula o código (ej. 2026-SIS-001)...",
            textvariable=self.search_var,
            width=360,
        ).pack(side="left", padx=12, pady=10)

        self.estado_var = ctk.StringVar(value="Todos")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["Todos", "Activo", "Atrasado", "Egresado", "Retirado"],
            variable=self.estado_var,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=8, pady=10)

        # Tabla scrollable
        self.table_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["white"], corner_radius=10)
        self.table_frame.pack(fill="both", expand=True)

    def cargar_datos(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        headers = ["Código", "Cédula", "Nombre Completo", "Programa", "Sem.", "Estado", "Saldo Restante", "Acciones"]
        widths = [110, 95, 200, 190, 45, 95, 115, 210]

        header_row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["navy"], corner_radius=6)
        header_row.pack(fill="x", padx=6, pady=(6, 4))
        for text, w in zip(headers, widths):
            ctk.CTkLabel(
                header_row, text=text, width=w, anchor="w",
                text_color=COLORS["white"], font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=4, pady=6)

        estudiantes = self.repo.get_all(self.search_var.get(), self.estado_var.get())
        for est in estudiantes:
            row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["bg_light"], corner_radius=6)
            row.pack(fill="x", padx=6, pady=3)

            estado_txt = f"{est.estado} (+{est.semestres_atraso})" if est.estado == "Atrasado" else est.estado
            saldo_color = COLORS["orange"] if est.restante > 0 else COLORS["green"]

            vals = [
                (est.codigo_estudiante, widths[0], COLORS["text_dark"]),
                (est.cedula, widths[1], COLORS["text_dark"]),
                (est.nombre_completo, widths[2], COLORS["text_dark"]),
                (est.programa.codigo_corto if est.programa else "-", widths[3], COLORS["text_muted"]),
                (str(est.semestre_actual), widths[4], COLORS["text_dark"]),
                (estado_txt, widths[5], COLORS["navy"]),
                (f"${est.restante:,.0f}", widths[6], saldo_color),
            ]
            for txt, w, color in vals:
                ctk.CTkLabel(
                    row, text=txt, width=w, anchor="w", text_color=color,
                    font=ctk.CTkFont(size=12, weight="bold" if color in (COLORS["orange"], COLORS["green"]) else "normal")
                ).pack(side="left", padx=4, pady=6)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="left", padx=4)

            ctk.CTkButton(
                actions, text="$ Abono", width=65, height=26,
                fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                command=lambda e=est: self.abrir_modal_pago(e)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="Editar", width=55, height=26,
                fg_color=COLORS["navy"], hover_color=COLORS["navy_hover"],
                command=lambda e=est: self.abrir_formulario(e)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="X", width=32, height=26,
                fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
                command=lambda e=est: self.eliminar_estudiante(e)
            ).pack(side="left", padx=2)

    def abrir_modal_pago(self, estudiante):
        modal = ctk.CTkToplevel(self)
        modal.title(f"Registrar Abono - {estudiante.nombre_completo}")
        modal.geometry("380x260")
        modal.grab_set()

        ctk.CTkLabel(modal, text=f"Saldo pendiente actual: ${estudiante.restante:,.0f}", font=ctk.CTkFont(weight="bold"), text_color=COLORS["orange"]).pack(pady=(16, 8))
        monto_entry = ctk.CTkEntry(modal, placeholder_text="Monto a abonar (ej. 400000)", width=280)
        monto_entry.pack(pady=6)
        obs_entry = ctk.CTkEntry(modal, placeholder_text="Observación (ej. Cuota 2)", width=280)
        obs_entry.pack(pady=6)

        def guardar():
            try:
                monto = float(monto_entry.get())
                if monto <= 0:
                    raise ValueError
                self.repo.registrar_pago(estudiante.id, monto, obs_entry.get() or "Abono a semestre")
                modal.destroy()
                self.cargar_datos()
                messagebox.showinfo("Éxito", "Abono registrado correctamente.")
            except ValueError:
                messagebox.showerror("Error", "Ingresa un monto numérico válido mayor a 0.")

        ctk.CTkButton(modal, text="Guardar Abono", fg_color=COLORS["green"], hover_color=COLORS["green_hover"], command=guardar).pack(pady=16)

    def abrir_formulario(self, estudiante=None):
        programas = self.prog_repo.get_all(solo_activos=True)
        if not programas:
            messagebox.showwarning("Aviso", "Primero registra al menos un programa técnico.")
            return

        modal = ctk.CTkToplevel(self)
        modal.title("Editar Estudiante" if estudiante else "Nuevo Estudiante")
        modal.geometry("430x460")
        modal.grab_set()

        prog_map = {f"{p.codigo_corto} - {p.nombre}": p.id for p in programas}
        prog_names = list(prog_map.keys())

        ced_e = ctk.CTkEntry(modal, placeholder_text="Cédula", width=340)
        nom_e = ctk.CTkEntry(modal, placeholder_text="Nombre completo", width=340)
        cor_e = ctk.CTkEntry(modal, placeholder_text="Correo electrónico", width=340)
        tel_e = ctk.CTkEntry(modal, placeholder_text="Teléfono / WhatsApp", width=340)
        sem_e = ctk.CTkEntry(modal, placeholder_text="Semestre actual (ej. 1)", width=340)
        abono_e = ctk.CTkEntry(modal, placeholder_text="Abono inicial (0 si no abona hoy)", width=340)

        prog_var = ctk.StringVar(value=prog_names[0])
        prog_menu = ctk.CTkOptionMenu(modal, values=prog_names, variable=prog_var, width=340, fg_color=COLORS["navy"])

        estado_var = ctk.StringVar(value=estudiante.estado if estudiante else "Activo")
        estado_menu = ctk.CTkOptionMenu(modal, values=["Activo", "Atrasado", "Egresado", "Retirado"], variable=estado_var, width=340, fg_color=COLORS["navy"])

        for w in [ced_e, nom_e, cor_e, tel_e, prog_menu, sem_e]:
            w.pack(pady=6)

        if estudiante:
            ced_e.insert(0, estudiante.cedula)
            nom_e.insert(0, estudiante.nombre_completo)
            cor_e.insert(0, estudiante.correo)
            tel_e.insert(0, estudiante.telefono)
            sem_e.insert(0, str(estudiante.semestre_actual))
            estado_menu.pack(pady=6)
        else:
            abono_e.pack(pady=6)

        def guardar():
            try:
                if estudiante:
                    self.repo.update(
                        estudiante.id,
                        cedula=ced_e.get(),
                        nombre_completo=nom_e.get(),
                        correo=cor_e.get(),
                        telefono=tel_e.get(),
                        programa_id=prog_map[prog_var.get()],
                        semestre_actual=int(sem_e.get() or 1),
                        estado=estado_var.get(),
                    )
                else:
                    self.repo.create(
                        cedula=ced_e.get(),
                        nombre_completo=nom_e.get(),
                        correo=cor_e.get(),
                        telefono=tel_e.get(),
                        programa_id=prog_map[prog_var.get()],
                        semestre_actual=int(sem_e.get() or 1),
                        abono_inicial=float(abono_e.get() or 0),
                    )
                modal.destroy()
                self.cargar_datos()
            except Exception as exc:
                messagebox.showerror("Error", f"No se pudo guardar: {exc}")

        ctk.CTkButton(modal, text="Guardar", fg_color=COLORS["green"], hover_color=COLORS["green_hover"], command=guardar).pack(pady=16)

    def eliminar_estudiante(self, estudiante):
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {estudiante.nombre_completo}?"):
            self.repo.delete(estudiante.id)
            self.cargar_datos()