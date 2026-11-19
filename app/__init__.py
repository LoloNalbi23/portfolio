"""Fábrica de la aplicación y registro de componentes Flask."""

from datetime import date

from dotenv import load_dotenv
from flask import Flask

load_dotenv()

from config import Config
from app.extensions import csrf, db, login_manager


def create_app(configuracion=Config):
    aplicacion = Flask(__name__)
    aplicacion.config.from_object(configuracion)
    if not aplicacion.config.get("SECRET_KEY"):
        raise RuntimeError("Falta SECRET_KEY. Copiá .env.example a .env y configurala.")
    if not aplicacion.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("Falta DATABASE_URL. Configurá la conexión MySQL en .env.")

    db.init_app(aplicacion)
    csrf.init_app(aplicacion)
    login_manager.init_app(aplicacion)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Iniciá sesión para acceder al modo de edición."

    from app import models  # noqa: F401
    from app.models import Usuario

    @login_manager.user_loader
    def cargar_usuario(usuario_id):
        try:
            return db.session.get(Usuario, int(usuario_id))
        except (TypeError, ValueError):
            return None

    from app.routes.auth import auth_bp
    from app.routes.edicion import edicion_bp
    from app.routes.main import main_bp

    aplicacion.register_blueprint(main_bp)
    aplicacion.register_blueprint(auth_bp)
    aplicacion.register_blueprint(edicion_bp)

    meses = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre")
    abreviados = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")

    @aplicacion.template_filter("mes_y_anio")
    def mes_y_anio(fecha):
        return f"{meses[fecha.month - 1]} {fecha.year}"

    @aplicacion.template_filter("fecha_corta")
    def fecha_corta(fecha):
        return f"{abreviados[fecha.month - 1]} {fecha.year}"

    @aplicacion.template_filter("icono_social")
    def icono_social(red):
        if red.nombre.lower() == "linkedin" and red.icono == "fa fa-linkedin":
            return "fa-brands fa-linkedin"
        return red.icono

    @aplicacion.context_processor
    def contexto_global():
        return {"fecha_actual": date.today()}

    return aplicacion
