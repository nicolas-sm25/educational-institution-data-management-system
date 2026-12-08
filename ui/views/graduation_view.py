import customtkinter as ctk
from tkinter import messagebox
from repositories.programa_repo import ProgramaRepository
from services.graduation_service import GraduacionService
from ui.theme import COLORS


class GraduacionView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.prog_repo = ProgramaRepository(db)
        self.grad_service = GraduacionService(db)
        self.check_vars = {}
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text="Proceso de Graduación y Exportación de Diplomas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            self,
            text="Selecciona el programa técnico. Desmarca a los estudiantes que van atrasados (sumarán +1 semestre de atraso).",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 12))

        bar = ctk.CTkFrame(self, fg_color=COLORS["white"], corner_radius=10)
        bar.pack(fill="x", pady=(0, 12))

        programas = self.prog_repo.get_all(solo_activos=True)
        self.prog_map = {f"{p.nombre} (Sem. {p.duracion_semestres})": p.id for p in programas}
        nombres = list(self.prog_map.keys()) if self.prog_map else ["Sin programas"]

        self.prog_var = ctk.StringVar(value=nombres[0])
        ctk.CTkOptionMenu(
            bar, values=nombres, variable=self.prog_var, width=420,
            fg_color=COLORS["navy"], button_color=COLORS["navy_hover"],
            command=lambda _: self.cargar_candidatos()
        ).pack(side="left", padx=12, pady=12)

        ctk.CTkButton(
            bar, text="Graduar Seleccionados y Exportar CSV/JSON",
            fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.confirmar_graduacion
        ).pack(side="right", padx=12, pady=12)

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["white"], corner_radius=10)
        self.list_frame.pack(fill="both", expand=True)

        if self.prog_map:
            self.cargar_candidatos()

    def cargar_candidatos(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        self.check_vars.clear()

        prog_id = self.prog_map.get(self.prog_var.get())
        if not prog_id:
            return

        candidatos = self.grad_service.obtener_candidatos_cohorte(prog_id)
        if not candidatos:
            ctk.CTkLabel(
                self.list_frame,
                text="No hay estudiantes activos pendientes por graduar en el último semestre de este programa.",
                text_color=COLORS["text_muted"]
            ).pack(pady=30)
            return

        for est in candidatos:
            var = ctk.BooleanVar(value=True)
            self.check_vars[est.id] = (var, est)

            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_light"], corner_radius=8)
            row.pack(fill="x", padx=8, pady=4)

            cb = ctk.CTkCheckBox(
                row,
                text=f"{est.codigo_estudiante}  •  {est.nombre_completo} (CC: {est.cedula})",
                variable=var,
                fg_color=COLORS["green"],
                hover_color=COLORS["green_hover"],
                font=ctk.CTkFont(size=13, weight="bold"),
            )
            cb.pack(side="left", padx=12, pady=10)

            estado_pago = "PAZ Y SALVO" if est.restante == 0 else f"SALDO PENDIENTE: ${est.restante:,.0f}"
            color_pago = COLORS["green"] if est.restante == 0 else COLORS["orange"]

            ctk.CTkLabel(
                row, text=estado_pago, text_color=color_pago,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="right", padx=14)

    def confirmar_graduacion(self):
        if not self.check_vars:
            return

        ids_graduados = []
        ids_atrasados = []
        con_deuda = []

        for est_id, (var, est) in self.check_vars.items():
            if var.get():
                ids_graduados.append(est_id)
                if est.restante > 0:
                    con_deuda.append(est.nombre_completo)
            else:
                ids_atrasados.append(est_id)

        if con_deuda:
            continuar = messagebox.askyesno(
                "Advertencia de Cartera",
                f"Los siguientes estudiantes seleccionados aún tienen saldo pendiente:\n- "
                + "\n- ".join(con_deuda)
                + "\n\n¿Deseas graduarlos de todas formas?"
            )
            if not continuar:
                return

        prog_id = self.prog_map[self.prog_var.get()]
        res = self.grad_service.procesar_graduacion(prog_id, ids_graduados, ids_atrasados)

        msg = (
            f"Proceso completado:\n"
            f"• Egresados marcados: {res['total_graduados']}\n"
            f"• Atrasados actualizados: {res['total_atrasados']}\n"
        )
        if res["ruta_csv"]:
            msg += f"\nArchivos generados en /exports:\n• {res['ruta_csv']}\n• {res['ruta_json']}"

        messagebox.showinfo("Graduación Exitosa", msg)
        self.cargar_candidatos()