from database.connection import init_db, SessionLocal
from database.datos_prueba import seed_database
from ui.app import ESATApp


def main():
    init_db()
    with SessionLocal() as db:
        seed_database(db)

    app = ESATApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()