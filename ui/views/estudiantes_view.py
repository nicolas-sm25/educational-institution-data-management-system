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
        self.prog_filter_map = {"Todas las Carreras": None}
        self._build_ui()
        self.cargar_datos()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Estudiantes y Pagos",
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

        # Barra de filtros
        filter_bar = ctk.CTkFrame(self, fg_color=COLORS["white"], corner_radius=10)
        filter_bar.pack(fill="x", pady=(0, 12))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.cargar_datos())

        ctk.CTkEntry(
            filter_bar,
            placeholder_text="Buscar nombre, cédula o código...",
            textvariable=self.search_var,
            width=240,
        ).pack(side="left", padx=(12, 6), pady=10)

        programas = self.prog_repo.get_all()
        for p in programas:
            self.prog_filter_map[f"{p.codigo_corto} - {p.nombre[:22]}"] = p.id

        self.carrera_var = ctk.StringVar(value="Todas las Carreras")
        ctk.CTkOptionMenu(
            filter_bar,
            values=list(self.prog_filter_map.keys()),
            variable=self.carrera_var,
            width=195,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=4, pady=10)

        self.semestre_var = ctk.StringVar(value="Todos Sem.")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["Todos Sem.", "Semestre 1", "Semestre 2", "Semestre 3", "Semestre 4"],
            variable=self.semestre_var,
            width=130,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=4, pady=10)

        self.pago_var = ctk.StringVar(value="Todos Pagos")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["Todos Pagos", "Pago Completo", "Pago Incompleto"],
            variable=self.pago_var,
            width=155,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=4, pady=10)

        self.estado_var = ctk.StringVar(value="Todos")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["Todos", "Activo", "Atrasado", "Egresado", "Retirado"],
            variable=self.estado_var,
            width=120,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=(4, 12), pady=10)

        self.table_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["white"], corner_radius=10)
        self.table_frame.pack(fill="both", expand=True)

    def cargar_datos(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        headers = ["Código", "Cédula", "Nombre Completo", "Carrera", "Sem.", "Estado", "Saldo Restante", "Acciones"]
        widths = [105, 95, 195, 70, 45, 95, 110, 275]

        header_row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["navy"], corner_radius=6)
        header_row.pack(fill="x", padx=6, pady=(6, 4))
        for text, w in zip(headers, widths):
            ctk.CTkLabel(
                header_row, text=text, width=w, anchor="w",
                text_color=COLORS["white"], font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=4, pady=6)

        prog_id = self.prog_filter_map.get(self.carrera_var.get())
        sem_txt = self.semestre_var.get()
        semestre = int(sem_txt.split()[-1]) if sem_txt != "Todos Sem." else None
        pago_filtro = "Todos" if self.pago_var.get() == "Todos Pagos" else self.pago_var.get()

        estudiantes = self.repo.get_all(
            filtro_texto=self.search_var.get(),
            estado=self.estado_var.get(),
            programa_id=prog_id,
            semestre=semestre,
            estado_pago=pago_filtro,
        )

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
                actions, text="$ Abono", width=62, height=26,
                fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                command=lambda e=est: self.abrir_modal_pago(e)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="Historial", width=66, height=26,
                fg_color=COLORS["orange"], hover_color=COLORS["orange_hover"],
                command=lambda e=est: self.abrir_historial(e)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="Editar", width=54, height=26,
                fg_color=COLORS["navy"], hover_color=COLORS["navy_hover"],
                command=lambda e=est: self.abrir_formulario(e)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="X", width=30, height=26,
                fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
                command=lambda e=est: self.eliminar_estudiante(e)
            ).pack(side="left", padx=2)

    def abrir_historial(self, estudiante):
        modal = ctk.CTkToplevel(self)
        modal.title(f"Historial Académico y Pagos - {estudiante.nombre_completo}")
        modal.geometry("540x430")
        modal.grab_set()

        info_card = ctk.CTkFrame(modal, fg_color=COLORS["bg_light"], corner_radius=8)
        info_card.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            info_card,
            text=f"{estudiante.codigo_estudiante}  •  {estudiante.nombre_completo}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(anchor="w", padx=12, pady=(8, 2))

        fecha_grad_txt = (
            estudiante.fecha_graduacion.strftime("%Y-%m-%d %H:%M")
            if estudiante.fecha_graduacion
            else "Aún no registrado como egresado"
        )
        color_grad = COLORS["green"] if estudiante.fecha_graduacion else COLORS["text_muted"]

        ctk.CTkLabel(
            info_card,
            text=f"Estado: {estudiante.estado}   |   Fecha de Graduación: {fecha_grad_txt}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=color_grad,
        ).pack(anchor="w", padx=12, pady=(0, 8))

        costo = estudiante.programa.costo_semestre if estudiante.programa else 0
        ctk.CTkLabel(
            modal,
            text=f"Valor Semestre: ${costo:,.0f}   |   Total Pagado: ${estudiante.total_pagado:,.0f}   |   Restante: ${estudiante.restante:,.0f}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["orange"] if estudiante.restante > 0 else COLORS["green"],
        ).pack(anchor="w", padx=18, pady=4)

        lista = ctk.CTkScrollableFrame(modal, fg_color=COLORS["white"], corner_radius=8)
        lista.pack(fill="both", expand=True, padx=16, pady=(4, 14))

        hdr = ctk.CTkFrame(lista, fg_color=COLORS["navy"], corner_radius=4)
        hdr.pack(fill="x", padx=4, pady=(4, 4))
        for t, w in [("Fecha", 130), ("Monto", 110), ("Observación", 220)]:
            ctk.CTkLabel(hdr, text=t, width=w, anchor="w", text_color=COLORS["white"], font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=6, pady=4)

        if not estudiante.pagos:
            ctk.CTkLabel(lista, text="No hay abonos registrados.", text_color=COLORS["text_muted"]).pack(pady=20)
        else:
            for p in sorted(estudiante.pagos, key=lambda x: x.fecha_pago, reverse=True):
                r = ctk.CTkFrame(lista, fg_color=COLORS["bg_light"], corner_radius=4)
                r.pack(fill="x", padx=4, pady=2)
                ctk.CTkLabel(r, text=p.fecha_pago.strftime("%Y-%m-%d %H:%M"), width=130, anchor="w", font=ctk.CTkFont(size=12)).pack(side="left", padx=6, pady=4)
                ctk.CTkLabel(r, text=f"${p.monto:,.0f}", width=110, anchor="w", text_color=COLORS["green"], font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=6, pady=4)
                ctk.CTkLabel(r, text=p.observacion, width=220, anchor="w", font=ctk.CTkFont(size=12)).pack(side="left", padx=6, pady=4)

    def abrir_modal_pago(self, estudiante):
        modal = ctk.CTkToplevel(self)
        modal.title(f"Registrar Abono - {estudiante.nombre_completo}")
        modal.geometry("380x250")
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
        default_prog = next((k for k, v in prog_map.items() if estudiante and v == estudiante.programa_id), prog_names[0])

        ced_e = ctk.CTkEntry(modal, placeholder_text="Cédula", width=340)
        nom_e = ctk.CTkEntry(modal, placeholder_text="Nombre completo", width=340)
        cor_e = ctk.CTkEntry(modal, placeholder_text="Correo electrónico", width=340)
        tel_e = ctk.CTkEntry(modal, placeholder_text="Teléfono / WhatsApp", width=340)
        sem_e = ctk.CTkEntry(modal, placeholder_text="Semestre actual (ej. 1)", width=340)
        abono_e = ctk.CTkEntry(modal, placeholder_text="Abono inicial (0 si no abona hoy)", width=340)

        prog_var = ctk.StringVar(value=default_prog)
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
