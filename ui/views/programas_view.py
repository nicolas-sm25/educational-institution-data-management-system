import customtkinter as ctk
from tkinter import messagebox
from repositories.programa_repo import ProgramaRepository
from ui.theme import COLORS


class ProgramasView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.repo = ProgramaRepository(db)
        self._build_ui()
        self.cargar_datos()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            top,
            text="Gestión de Programas Técnicos / Carreras",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="+ Nuevo Técnico",
            fg_color=COLORS["green"],
            hover_color=COLORS["green_hover"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.abrir_formulario(),
        ).pack(side="right")

        self.table_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["white"], corner_radius=10)
        self.table_frame.pack(fill="both", expand=True)

    def cargar_datos(self):
        for w in self.table_frame.winfo_children():
            w.destroy()

        headers = ["Sigla", "Nombre del Programa Técnico", "Duración", "Costo Semestre", "Acciones"]
        widths = [80, 420, 120, 150, 140]

        header_row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["navy"], corner_radius=6)
        header_row.pack(fill="x", padx=6, pady=(6, 4))
        for text, w in zip(headers, widths):
            ctk.CTkLabel(
                header_row, text=text, width=w, anchor="w",
                text_color=COLORS["white"], font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=4, pady=6)

        for pr in self.repo.get_all():
            row = ctk.CTkFrame(self.table_frame, fg_color=COLORS["bg_light"], corner_radius=6)
            row.pack(fill="x", padx=6, pady=3)

            vals = [
                (pr.codigo_corto, widths[0], COLORS["navy"]),
                (pr.nombre, widths[1], COLORS["text_dark"]),
                (f"{pr.duracion_semestres} semestres", widths[2], COLORS["text_muted"]),
                (f"${pr.costo_semestre:,.0f}", widths[3], COLORS["green"]),
            ]
            for txt, w, color in vals:
                ctk.CTkLabel(
                    row, text=txt, width=w, anchor="w", text_color=color,
                    font=ctk.CTkFont(size=12, weight="bold" if color in (COLORS["navy"], COLORS["green"]) else "normal")
                ).pack(side="left", padx=4, pady=6)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="left", padx=4)

            ctk.CTkButton(
                actions, text="Editar", width=62, height=26,
                fg_color=COLORS["navy"], hover_color=COLORS["navy_hover"],
                command=lambda p=pr: self.abrir_formulario(p)
            ).pack(side="left", padx=2)

            ctk.CTkButton(
                actions, text="X", width=32, height=26,
                fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
                command=lambda p=pr: self.eliminar(p)
            ).pack(side="left", padx=2)

    def abrir_formulario(self, programa=None):
        modal = ctk.CTkToplevel(self)
        modal.title("Editar Programa Técnico" if programa else "Nuevo Programa Técnico")
        modal.geometry("410x310")
        modal.grab_set()

        nom_e = ctk.CTkEntry(modal, placeholder_text="Nombre del técnico", width=330)
        cod_e = ctk.CTkEntry(modal, placeholder_text="Sigla (ej. SIS, CON, ENF)", width=330)
        dur_e = ctk.CTkEntry(modal, placeholder_text="Duración en semestres (ej. 3)", width=330)
        cos_e = ctk.CTkEntry(modal, placeholder_text="Costo por semestre (ej. 1200000)", width=330)

        for w in [nom_e, cod_e, dur_e, cos_e]:
            w.pack(pady=6)

        if programa:
            nom_e.insert(0, programa.nombre)
            cod_e.insert(0, programa.codigo_corto)
            dur_e.insert(0, str(programa.duracion_semestres))
            cos_e.insert(0, str(int(programa.costo_semestre)))

        def guardar():
            try:
                if programa:
                    self.repo.update(
                        programa.id,
                        nombre=nom_e.get().strip(),
                        codigo_corto=cod_e.get().strip().upper(),
                        duracion_semestres=int(dur_e.get()),
                        costo_semestre=float(cos_e.get()),
                    )
                else:
                    self.repo.create(
                        nom_e.get(),
                        cod_e.get(),
                        int(dur_e.get()),
                        float(cos_e.get()),
                    )
                modal.destroy()
                self.cargar_datos()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ctk.CTkButton(modal, text="Guardar", fg_color=COLORS["green"], hover_color=COLORS["green_hover"], command=guardar).pack(pady=14)

    def eliminar(self, programa):
        if messagebox.askyesno("Confirmar", f"¿Eliminar el programa {programa.nombre}?"):
            self.repo.delete(programa.id)
            self.cargar_datos()
