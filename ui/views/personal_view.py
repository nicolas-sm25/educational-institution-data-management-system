import customtkinter as ctk
from tkinter import messagebox
from database.models.models import Docente, Administrativo
from repositories.persona_repo import PersonaRepository
from repositories.programa_repo import ProgramaRepository
from ui.theme import COLORS


class PersonalView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.docente_repo = PersonaRepository(db, Docente)
        self.admin_repo = PersonaRepository(db, Administrativo)
        self.prog_repo = ProgramaRepository(db)
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text="Docentes, Administrativos y Programas Técnicos",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(anchor="w", pady=(0, 10))

        self.tabs = ctk.CTkTabview(
            self,
            segmented_button_selected_color=COLORS["navy"],
            segmented_button_selected_hover_color=COLORS["navy_hover"],
        )
        self.tabs.pack(fill="both", expand=True)

        self.tab_doc = self.tabs.add("Docentes")
        self.tab_adm = self.tabs.add("Administrativos")
        self.tab_prg = self.tabs.add("Programas Técnicos")

        self._setup_persona_tab(self.tab_doc, self.docente_repo, "especialidad", "Especialidad")
        self._setup_persona_tab(self.tab_adm, self.admin_repo, "cargo", "Cargo")
        self._setup_programas_tab(self.tab_prg)

    def _setup_persona_tab(self, parent, repo, extra_field, extra_label):
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", pady=6)

        list_frame = ctk.CTkScrollableFrame(parent, fg_color=COLORS["white"])
        list_frame.pack(fill="both", expand=True, pady=4)

        def refresh():
            for w in list_frame.winfo_children():
                w.destroy()
            for p in repo.get_all():
                row = ctk.CTkFrame(list_frame, fg_color=COLORS["bg_light"])
                row.pack(fill="x", padx=6, pady=3)
                info = f"{p.cedula}  |  {p.nombre_completo}  |  {getattr(p, extra_field)}  |  {p.correo}  |  {p.telefono}"
                ctk.CTkLabel(row, text=info, anchor="w").pack(side="left", padx=10, pady=6)
                ctk.CTkButton(
                    row, text="Eliminar", width=70, height=26,
                    fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
                    command=lambda pid=p.id: (repo.delete(pid), refresh())
                ).pack(side="right", padx=6)

        def nuevo():
            modal = ctk.CTkToplevel(self)
            modal.title("Nuevo Registro")
            modal.geometry("380x340")
            modal.grab_set()
            ced = ctk.CTkEntry(modal, placeholder_text="Cédula", width=310)
            nom = ctk.CTkEntry(modal, placeholder_text="Nombre completo", width=310)
            cor = ctk.CTkEntry(modal, placeholder_text="Correo", width=310)
            tel = ctk.CTkEntry(modal, placeholder_text="Teléfono", width=310)
            ext = ctk.CTkEntry(modal, placeholder_text=extra_label, width=310)
            for w in [ced, nom, cor, tel, ext]:
                w.pack(pady=6)

            def save():
                try:
                    repo.create(
                        cedula=ced.get(),
                        nombre_completo=nom.get(),
                        correo=cor.get(),
                        telefono=tel.get(),
                        **{extra_field: ext.get()},
                    )
                    modal.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Error", str(exc))

            ctk.CTkButton(modal, text="Guardar", fg_color=COLORS["green"], command=save).pack(pady=12)

        ctk.CTkButton(top, text="+ Agregar Registro", fg_color=COLORS["green"], hover_color=COLORS["green_hover"], command=nuevo).pack(side="right")
        refresh()

    def _setup_programas_tab(self, parent):
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", pady=6)
        list_frame = ctk.CTkScrollableFrame(parent, fg_color=COLORS["white"])
        list_frame.pack(fill="both", expand=True, pady=4)

        def refresh():
            for w in list_frame.winfo_children():
                w.destroy()
            for pr in self.prog_repo.get_all():
                row = ctk.CTkFrame(list_frame, fg_color=COLORS["bg_light"])
                row.pack(fill="x", padx=6, pady=3)
                txt = f"[{pr.codigo_corto}] {pr.nombre}  |  Duración: {pr.duracion_semestres} sem.  |  Costo Semestre: ${pr.costo_semestre:,.0f}"
                ctk.CTkLabel(row, text=txt, anchor="w").pack(side="left", padx=10, pady=6)
                ctk.CTkButton(
                    row, text="Eliminar", width=70, height=26,
                    fg_color=COLORS["danger"],
                    command=lambda pid=pr.id: (self.prog_repo.delete(pid), refresh())
                ).pack(side="right", padx=6)

        def nuevo():
            modal = ctk.CTkToplevel(self)
            modal.title("Nuevo Programa Técnico")
            modal.geometry("390x310")
            modal.grab_set()
            nom = ctk.CTkEntry(modal, placeholder_text="Nombre del técnico", width=320)
            cod = ctk.CTkEntry(modal, placeholder_text="Sigla (ej. GAS, MEC)", width=320)
            dur = ctk.CTkEntry(modal, placeholder_text="Duración en semestres (ej. 3)", width=320)
            cos = ctk.CTkEntry(modal, placeholder_text="Costo por semestre (ej. 1200000)", width=320)
            for w in [nom, cod, dur, cos]:
                w.pack(pady=6)

            def save():
                try:
                    self.prog_repo.create(nom.get(), cod.get(), int(dur.get()), float(cos.get()))
                    modal.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Error", str(exc))

            ctk.CTkButton(modal, text="Guardar Programa", fg_color=COLORS["green"], command=save).pack(pady=12)

        ctk.CTkButton(top, text="+ Nuevo Programa", fg_color=COLORS["green"], command=nuevo).pack(side="right")
        refresh()