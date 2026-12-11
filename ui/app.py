import os
import customtkinter as ctk
from PIL import Image
from database.connection import SessionLocal
from ui.theme import COLORS, resource_path
from ui.views.estudiantes_view import EstudiantesView
from ui.views.docentes_view import DocentesView
from ui.views.administrativos_view import AdministrativosView
from ui.views.programas_view import ProgramasView
from ui.views.graduation_view import GraduacionView


class ESATApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("ESAT - Sistema de Gestión Académica y Administrativa (Beta)")
        self.geometry("1320x760")
        self.minsize(1150, 680)
        self.configure(fg_color=COLORS["bg_light"])

        self.db = SessionLocal()
        self.nav_buttons = {}
        self.current_view = None

        self._build_layout()
        self.show_view("estudiantes")

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=COLORS["navy"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        logo_card = ctk.CTkFrame(self.sidebar, fg_color=COLORS["white"], corner_radius=12)
        logo_card.pack(fill="x", padx=16, pady=(18, 20))

        logo_path = resource_path(os.path.join("assets", "logo_esat.jpeg"))
        if os.path.exists(logo_path):
            pil_img = Image.open(logo_path)
            self.logo_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(175, 175))
            ctk.CTkLabel(logo_card, image=self.logo_image, text="").pack(pady=8)
        else:
            ctk.CTkLabel(
                logo_card,
                text="ESAT\nEducación, Salud,\nArte y Turismo",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=COLORS["navy"],
            ).pack(pady=20)

        menu_items = [
            ("estudiantes", "  Estudiantes"),
            ("docentes", "  Docentes"),
            ("administrativos", "  Administrativos"),
            ("programas", "  Técnicos / Carreras"),
            ("graduacion", "  Graduaciones"),
        ]

        for key, label in menu_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=8,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="transparent",
                text_color=COLORS["white"],
                hover_color=COLORS["navy_hover"],
                command=lambda k=key: self.show_view(k),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[key] = btn

        ctk.CTkLabel(
            self.sidebar,
            text="Versión Beta • SQLite Local",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        ).pack(side="bottom", pady=14)

        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["bg_light"])
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

    def show_view(self, view_key: str):
        for key, btn in self.nav_buttons.items():
            if key == view_key:
                btn.configure(fg_color=COLORS["orange"], hover_color=COLORS["orange_hover"])
            else:
                btn.configure(fg_color="transparent", hover_color=COLORS["navy_hover"])

        if self.current_view is not None:
            self.current_view.destroy()

        views_map = {
            "estudiantes": EstudiantesView,
            "docentes": DocentesView,
            "administrativos": AdministrativosView,
            "programas": ProgramasView,
            "graduacion": GraduacionView,
        }
        view_cls = views_map[view_key]
        self.current_view = view_cls(self.main_container, self.db)
        self.current_view.grid(row=0, column=0, sticky="nsew")

    def on_closing(self):
        self.db.close()
        self.destroy()
