import customtkinter as ctk
from services.dashboard_service import DashboardService
from ui.theme import COLORS


class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.service = DashboardService(db)
        self._build_ui()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            header,
            text="Panel de Control Institucional",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["navy"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="Resumen en tiempo real de estudiantes, cartera pendiente y candidatos a grado",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w")

        datos = self.service.obtener_resumen()

        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", pady=10)
        for col in range(3):
            cards_frame.grid_columnconfigure(col, weight=1)

        tarjetas = [
            ("Estudiantes Activos", str(datos["total_activos"]), COLORS["navy"]),
            ("Candidatos a Grado", str(datos["candidatos_grado"]), COLORS["green"]),
            ("Cartera Pendiente", f"${datos['cartera_pendiente']:,.0f}", COLORS["orange"]),
            ("Egresados Históricos", str(datos["total_egresados"]), COLORS["green"]),
            ("Estudiantes Atrasados", str(datos["total_atrasados"]), COLORS["orange"]),
            ("Docentes / Administrativos", f"{datos['total_docentes']} / {datos['total_administrativos']}", COLORS["navy"]),
        ]

        for idx, (titulo, valor, accent) in enumerate(tarjetas):
            row, col = divmod(idx, 3)
            card = ctk.CTkFrame(
                cards_frame,
                fg_color=COLORS["white"],
                corner_radius=12,
                border_width=1,
                border_color=COLORS["border"],
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

            top_bar = ctk.CTkFrame(card, height=6, fg_color=accent, corner_radius=6)
            top_bar.pack(fill="x", padx=12, pady=(10, 8))

            ctk.CTkLabel(
                card,
                text=titulo,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", padx=16)

            ctk.CTkLabel(
                card,
                text=valor,
                font=ctk.CTkFont(size=28, weight="bold"),
                text_color=COLORS["text_dark"],
            ).pack(anchor="w", padx=16, pady=(4, 16))