"""Crea o reinicia las nueve tablas definidas en docs/schema.sql."""

import argparse
from pathlib import Path
import sys

from sqlalchemy import text

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Inicializa el esquema MySQL del portfolio.")
    parser.add_argument("--reset", action="store_true", help="Confirma que se eliminen y creen las tablas.")
    argumentos = parser.parse_args()
    if not argumentos.reset:
        parser.error("La operación borra las tablas existentes. Para confirmarla, agregá --reset.")

    aplicacion = create_app()
    archivo_sql = RAIZ / "docs" / "schema.sql"
    instrucciones = []
    for parte in archivo_sql.read_text(encoding="utf-8-sig").split(";"):
        codigo_sql = [
            linea for linea in parte.splitlines()
            if linea.strip() and not linea.lstrip().startswith("--")
        ]
        if codigo_sql:
            instrucciones.append(parte.strip())
    with aplicacion.app_context(), db.engine.begin() as conexion:
        for instruccion in instrucciones:
            conexion.execute(text(instruccion))
    print("Esquema inicializado desde docs/schema.sql.")


if __name__ == "__main__":
    main()
