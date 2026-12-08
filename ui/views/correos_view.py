import threading
import customtkinter as ctk
from tkinter import messagebox
from database.models.models import Docente, Administrativo
from repositories.estudiante_repo import EstudianteRepository
from repositories.persona_repo import PersonaRepository
from services.email_service import EmailService
from ui.theme import COLORS


class CorreosView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.est_repo = EstudianteRepository(db)
        self.doc_repo = PersonaRepository(db, Docente)
        self.adm_repo = PersonaRepository(db, Administrativo)
        self.email_service = EmailService()
        self.dest_checks = []
        self._build_ui()
        self.cargar_destinatarios("Estudiantes")

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text="Envío de Comunicados por Correo Electrónico",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(anchor="w", pady=(0, 10))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Panel izquierdo: Selección de destinatarios
        left = ctk.CTkFrame(body, fg_color=COLORS["white"], corner_radius=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        top_left = ctk.CTkFrame(left, fg_color="transparent")
        top_left.pack(fill="x", padx=12, pady=10)

        self.grupo_var = ctk.StringVar(value="Estudiantes")
        ctk.CTkOptionMenu(
            top_left,
            values=["Estudiantes", "Docentes", "Administrativos"],
            variable=self.grupo_var,
            fg_color=COLORS["navy"],
            command=self.cargar_destinatarios,
        ).pack(side="left")

        ctk.CTkButton(
            top_left, text="Marcar Todos", width=110,
            fg_color=COLORS["orange"], hover_color=COLORS["orange_hover"],
            command=lambda: [v.set(True) for v, _ in self.dest_checks]
        ).pack(side="right")

        self.dest_list = ctk.CTkScrollableFrame(left, fg_color=COLORS["bg_light"])
        self.dest_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Panel derecho: Credenciales SMTP y Redacción
        right = ctk.CTkFrame(body, fg_color=COLORS["white"], corner_radius=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(right, text="Configuración Remitente (Gmail SMTP)", font=ctk.CTkFont(weight="bold"), text_color=COLORS["navy"]).pack(anchor="w", padx=14, pady=(12, 4))

        self.remitente_e = ctk.CTkEntry(right, placeholder_text="Tu correo Gmail remitente", width=400)
        self.remitente_e.insert(0, "sorianomedinanicolas@gmail.com")
        self.remitente_e.pack(fill="x", padx=14, pady=4)

        self.pass_e = ctk.CTkEntry(right, placeholder_text="Contraseña de Aplicación de Google (16 letras)", show="*", width=400)
        self.pass_e.pack(fill="x", padx=14, pady=4)

        ctk.CTkLabel(
            right,
            text="Variables disponibles: {nombre}, {codigo}, {programa}, {restante}",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["orange"],
        ).pack(anchor="w", padx=14, pady=(10, 2))

        self.asunto_e = ctk.CTkEntry(right, placeholder_text="Asunto del correo")
        self.asunto_e.insert(0, "Información Académica ESAT - {nombre}")
        self.asunto_e.pack(fill="x", padx=14, pady=4)

        self.cuerpo_txt = ctk.CTkTextbox(right, height=180)
        self.cuerpo_txt.insert(
            "1.0",
            "Cordial saludo {nombre},\n\n"
            "Desde la coordinación académica de ESAT te informamos sobre tu estado en el programa {programa} (Código: {codigo}).\n"
            "Saldo pendiente actual: {restante}.\n\n"
            "Atentamente,\nAdministración ESAT."
        )
        self.cuerpo_txt.pack(fill="both", expand=True, padx=14, pady=6)

        self.send_btn = ctk.CTkButton(
            right,
            text="Enviar Correos a Seleccionados",
            height=38,
            fg_color=COLORS["green"],
            hover_color=COLORS["green_hover"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.enviar_correos,
        )
        self.send_btn.pack(fill="x", padx=14, pady=(4, 14))

    def cargar_destinatarios(self, grupo: str):
        for w in self.dest_list.winfo_children():
            w.destroy()
        self.dest_checks.clear()

        registros = []
        if grupo == "Estudiantes":
            for e in self.est_repo.get_all():
                registros.append({
                    "nombre_completo": e.nombre_completo,
                    "correo": e.correo,
                    "codigo_estudiante": e.codigo_estudiante,
                    "programa": e.programa.nombre if e.programa else "N/A",
                    "restante": e.restante,
                })
        elif grupo == "Docentes":
            for d in self.doc_repo.get_all():
                registros.append({"nombre_completo": d.nombre_completo, "correo": d.correo})
        else:
            for a in self.adm_repo.get_all():
                registros.append({"nombre_completo": a.nombre_completo, "correo": a.correo})

        for item in registros:
            var = ctk.BooleanVar(value=False)
            self.dest_checks.append((var, item))
            ctk.CTkCheckBox(
                self.dest_list,
                text=f"{item['nombre_completo']} ({item['correo']})",
                variable=var,
                fg_color=COLORS["green"],
            ).pack(anchor="w", padx=8, pady=4)

    def enviar_correos(self):
        seleccionados = [item for var, item in self.dest_checks if var.get()]
        if not seleccionados:
            messagebox.showwarning("Aviso", "Selecciona al menos un destinatario.")
            return

        remitente = self.remitente_e.get()
        password = self.pass_e.get()
        asunto = self.asunto_e.get()
        cuerpo = self.cuerpo_txt.get("1.0", "end").strip()

        self.send_btn.configure(state="disabled", text="Enviando correos...")

        def worker():
            try:
                res = self.email_service.enviar_correos_lote(remitente, password, seleccionados, asunto, cuerpo)
                self.after(0, lambda: messagebox.showinfo("Envío Finalizado", f"Enviados: {res['enviados']}\nFallidos: {res['fallidos']}"))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Error SMTP", str(exc)))
            finally:
                self.after(0, lambda: self.send_btn.configure(state="normal", text="Enviar Correos a Seleccionados"))

        threading.Thread(target=worker, daemon=True).start()