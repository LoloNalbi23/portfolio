"""Punto de entrada de Gunicorn y ejecución local."""

from app import create_app

app = create_app()

if __name__ == "__main__":
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Configurá SECRET_KEY en el archivo .env antes de iniciar.")
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("Configurá DATABASE_URL en el archivo .env antes de iniciar.")
    app.run(debug=app.config.get("DEBUG", False))
