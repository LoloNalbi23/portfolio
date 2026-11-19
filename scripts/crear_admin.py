"""Crea el único administrador sin guardar credenciales en archivos."""

from getpass import getpass
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Usuario  # noqa: E402


def main():
    aplicacion = create_app()
    with aplicacion.app_context():
        if Usuario.query.first():
            print("Ya existe un administrador. No hay registro público ni se creó otro usuario.")
            return
        username = input("Usuario administrador: ").strip()
        if not username or len(username) > 50:
            raise SystemExit("El usuario debe tener entre 1 y 50 caracteres.")
        print("La contraseña no se mostrará mientras escribís; es el comportamiento seguro de la terminal.")
        clave = getpass("Contraseña (mínimo 12 caracteres): ")
        confirmacion = getpass("Repetí la contraseña: ")
        if len(clave) < 12:
            raise SystemExit("La contraseña debe tener al menos 12 caracteres.")
        if clave != confirmacion:
            raise SystemExit("Las contraseñas no coinciden.")
        usuario = Usuario(username=username)
        usuario.password = clave
        db.session.add(usuario)
        db.session.commit()
        print("Administrador creado. La contraseña se guardó únicamente como hash.")


if __name__ == "__main__":
    main()
