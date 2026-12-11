import customtkinter as ctk
from tkinter import messagebox
from database.models.models import Docente
from repositories.persona_repo import PersonaRepository
from ui.theme import COLORS


class DocentesView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.repo = PersonaRepository(db, Docente)
        self._build_ui()
        self.cargar_datos()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Docentes y Nómina",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="+ Nuevo Docente",
            fg_color=COLORS["green"],
            hover_color=COLORS["green_hover"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.abrir_formulario(),
        ).pack(side="right")

        filter_bar = ctk.CTkFrame(self, fg_color=COLORS["white"], corner_radius=10)
        filter_bar.pack(fill="x", pady=(0, 12))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.cargar_datos())

        ctk.CTkEntry(
            filter_bar,
            placeholder_text="Buscar docente por nombre o cédula...",
            textvariable=self.search_var,
            width=320,
        ).pack(side="left", padx=12, pady=10)

        self.pago_var = ctk.StringVar(value="Todos")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["Todos", "Pagado", "Pendiente"],
            variable=self.pago_var,
            fg_color=COLORS["navy"],
            button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_datos(),
        ).pack(side="left", padx=8, pady=10)

        self.table_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["white"], corner_radius=10)
        self.table_frame.pack(fill="both", expand=True)

    def cargar_datos(self):
        for w in self.table_frame.winfo_children():
            w.destroy()

        headers = ["Cédula", "Nombre Completo", "Especialidad", "Teléfono", "Estado Pago", "Acciones"]
        widths = [100, 210, 180, 110, 115, 225]

        header_row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["navy"], corner_radius=6)
        header_row.pack(fill="x", padx=6, pady=(6, 4))
        for text, w in zip(headers, widths):
            ctk.CTkLabel(
                header_row, text=text, width=w, anchor="w",
                text_color=COLORS["white"], font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=4, pady=6)

        for doc in self.repo.get_all(self.search_var.get(), self.pago_var.get()):
            row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["bg_light"], corner_radius=6)
            row.pack(fill="x", padx=6, pady=3)

            pago_txt = "PAGADO" if doc.pagado else "PENDIENTE"
            pago_color = COLORS["green"] if doc.pagado else COLORS["orange"]

            vals = [
                (doc.cedula, widths[0], COLORS["text_dark"]),
                (doc.nombre_completo, widths[1], COLORS["text_dark"]),
                (doc.especialidad, widths[2], COLORS["text_muted"]),
                (doc.telefono, widths[3], COLORS["text_dark"]),
                (pago_txt, widths[4], pago_color),
            ]
            for txt, w, color in vals:
                ctk.CTkLabel(
                    row, text=txt, width=w, anchor="w", text_color=color,
                    font=ctk.CTkFont(size=12, weight="bold" if color in (COLORS["green"], COLORS["orange"]) else "normal")
                ).pack(side="left", padx=4, pady=6)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="left", padx=4)

            btn_pago_txt = "Desmarcar" if doc.pagado else "$ Pagar"
            btn_pago_col = COLORS["orange"] if doc.pagado else COLORS["green"]
            btn_pago_hov = COLORS["orange_hover"] if doc.pagado else COLORS["green_hover"]

            ctk.CTkButton(
                actions, text=btn_pago_txt, width=82, height=26,
                fg_color=btn_pago_col, hover_color=btn_pago_hov,
                command=lambda pid=doc.id: (self.repo.alternar_pago(pid), self.cargar_datos())
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="Editar", width=56, height=26,
                fg_color=COLORS["navy"], hover_color=COLORS["navy_hover"],
                command=lambda d=doc: self.abrir_formulario(d)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="X", width=30, height=26,
                fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
                command=lambda d=doc: self.eliminar(d)
            ).pack(side="left", padx=2)

    def abrir_formulario(self, docente=None):
        modal = ctk.CTkToplevel(self)
        modal.title("Editar Docente" if docente else "Nuevo Docente")
        modal.geometry("400x360")
        modal.grab_set()

        ced_e = ctk.CTkEntry(modal, placeholder_text="Cédula", width=320)
        nom_e = ctk.CTkEntry(modal, placeholder_text="Nombre completo", width=320)
        cor_e = ctk.CTkEntry(modal, placeholder_text="Correo electrónico", width=320)
        tel_e = ctk.CTkEntry(modal, placeholder_text="Teléfono", width=320)
        esp_e = ctk.CTkEntry(modal, placeholder_text="Especialidad / Área", width=320)
        pagado_var = ctk.BooleanVar(value=docente.pagado if docente else False)
        pagado_cb = ctk.CTkCheckBox(modal, text="Pago realizado este periodo", variable=pagado_var, fg_color=COLORS["green"])

        for w in [ced_e, nom_e, cor_e, tel_e, esp_e]:
            w.pack(pady=6)
        pagado_cb.pack(pady=8)

        if docente:
            ced_e.insert(0, docente.cedula)
            nom_e.insert(0, docente.nombre_completo)
            cor_e.insert(0, docente.correo)
            tel_e.insert(0, docente.telefono)
            esp_e.insert(0, docente.especialidad)

        def guardar():
            try:
                datos = dict(
                    cedula=ced_e.get(),
                    nombre_completo=nom_e.get(),
                    correo=cor_e.get(),
                    telefono=tel_e.get(),
                    especialidad=esp_e.get(),
                    pagado=pagado_var.get(),
                )
                if docente:
                    self.repo.update(docente.id, **datos)
                else:
                    self.repo.create(**datos)
                modal.destroy()
                self.cargar_datos()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ctk.CTkButton(modal, text="Guardar", fg_color=COLORS["green"], hover_color=COLORS["green_hover"], command=guardar).pack(pady=12)

    def eliminar(self, docente):
        if messagebox.askyesno("Confirmar", f"¿Eliminar al docente {docente.nombre_completo}?"):
            self.repo.delete(docente.id)
            self.cargar_datos()
