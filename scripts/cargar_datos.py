"""Valida y carga el contenido real de datos_iniciales en una transacción."""

import argparse
from datetime import date, datetime
import json
from pathlib import Path
import sys
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Archivo, Educacion, Experiencia, Habilidad, Perfil, Proyecto, RedSocial  # noqa: E402
from app.models.proyecto import proyecto_habilidad  # noqa: E402
from app.services.archivos import crear_archivo_cv, crear_archivo_imagen  # noqa: E402

DIRECTORIO_DATOS = RAIZ / "datos_iniciales"
DIRECTORIO_ARCHIVOS = DIRECTORIO_DATOS / "archivos"


def elementos(bloque):
    if isinstance(bloque, list):
        return bloque
    if isinstance(bloque, dict):
        return bloque.get("items", [])
    return []


def referencia_tecnologia(valor):
    """Acepta un nombre simple o un objeto {nombre, tipo} para evitar ambigüedades."""
    if isinstance(valor, dict):
        return str(valor.get("nombre", "")).strip(), valor.get("tipo")
    if isinstance(valor, str):
        return valor.strip(), None
    return "", None


def fecha_iso(valor, campo):
    if not isinstance(valor, str):
        raise ValueError(f"{campo}: la fecha debe ser texto AAAA-MM o AAAA-MM-DD.")
    for formato in ("%Y-%m-%d", "%Y-%m"):
        try:
            fecha = datetime.strptime(valor, formato).date()
            return fecha.replace(day=1) if formato == "%Y-%m" else fecha
        except ValueError:
            pass
    raise ValueError(f"{campo}: '{valor}' no respeta AAAA-MM o AAAA-MM-DD.")


def nombre_archivo(valor, campo, obligatorio=False):
    if valor is None or not str(valor).strip():
        if obligatorio:
            raise ValueError(f"{campo}: falta el nombre del archivo.")
        return None
    nombre = str(valor).strip()
    if Path(nombre).name != nombre:
        raise ValueError(f"{campo}: indicá solo el nombre, sin carpetas: {nombre}")
    ruta = DIRECTORIO_ARCHIVOS / nombre
    if not ruta.is_file():
        raise ValueError(f"{campo}: no existe datos_iniciales/archivos/{nombre}.")
    return nombre


def validar(datos):
    errores = []
    if not isinstance(datos, dict):
        raise ValueError("El JSON debe contener un objeto en la raíz.")
    perfil = datos.get("perfil", {})
    if not isinstance(perfil, dict) or not str(perfil.get("nombre", "")).strip():
        errores.append("perfil.nombre es obligatorio.")
        perfil = {}
    redes = elementos(datos.get("redes_sociales", {}))
    educaciones = elementos(datos.get("educacion", {}))
    experiencias = elementos(datos.get("experiencia", {}))
    habilidades = elementos(datos.get("habilidades", {}))
    proyectos = elementos(datos.get("proyectos", {}))

    for indice, registro in enumerate(redes, 1):
        for campo in ("nombre", "url", "icono"):
            if not str(registro.get(campo, "")).strip():
                errores.append(f"redes_sociales #{indice}: falta {campo}.")
        direccion = urlparse(str(registro.get("url", "")))
        if direccion.scheme not in {"http", "https"} or not direccion.netloc:
            errores.append(f"redes_sociales #{indice}.url debe comenzar con http:// o https://.")
    for indice, registro in enumerate(educaciones, 1):
        for campo in ("institucion", "titulo", "anio_inicio"):
            if registro.get(campo) in (None, ""):
                errores.append(f"educacion #{indice}: falta {campo}.")
        try:
            if registro.get("anio_inicio") not in (None, ""):
                inicio = int(registro["anio_inicio"])
                fin = int(registro["anio_fin"]) if registro.get("anio_fin") not in (None, "") else None
                if fin is not None and fin < inicio:
                    errores.append(f"educacion #{indice}: anio_fin es anterior a anio_inicio.")
        except (TypeError, ValueError):
            errores.append(f"educacion #{indice}: los años deben ser numéricos.")
        try:
            nombre_archivo(registro.get("logo"), f"educacion #{indice}.logo")
        except ValueError as error:
            errores.append(str(error))
    for indice, registro in enumerate(experiencias, 1):
        for campo in ("empresa", "puesto", "fecha_inicio"):
            if not registro.get(campo):
                errores.append(f"experiencia #{indice}: falta {campo}.")
        try:
            inicio = fecha_iso(registro.get("fecha_inicio"), f"experiencia #{indice}.fecha_inicio")
            if registro.get("fecha_fin"):
                fin = fecha_iso(registro["fecha_fin"], f"experiencia #{indice}.fecha_fin")
                if fin < inicio:
                    errores.append(f"experiencia #{indice}: fecha_fin es anterior a fecha_inicio.")
        except ValueError as error:
            errores.append(str(error))
    tipos_por_nombre = {}
    habilidades_vistas = set()
    for indice, registro in enumerate(habilidades, 1):
        for campo in ("nombre", "tipo", "nivel"):
            if registro.get(campo) in (None, ""):
                errores.append(f"habilidades #{indice}: falta {campo}.")
        if registro.get("tipo") not in ("dura", "agil", "blanda", "idioma"):
            errores.append(f"habilidades #{indice}: tipo debe ser dura, agil, blanda o idioma.")
        try:
            nivel = int(registro.get("nivel"))
            if nivel < 0 or nivel > 100:
                errores.append(f"habilidades #{indice}: nivel debe estar entre 0 y 100.")
        except (TypeError, ValueError):
            errores.append(f"habilidades #{indice}: nivel debe ser un número entero.")
        if registro.get("nombre"):
            clave_habilidad = (str(registro["nombre"]), registro.get("tipo"))
            if clave_habilidad in habilidades_vistas:
                errores.append(f"habilidades #{indice}: el nombre y el tipo ya están repetidos.")
            habilidades_vistas.add(clave_habilidad)
            tipos_por_nombre.setdefault(str(registro["nombre"]).strip(), set()).add(registro.get("tipo"))

    for indice, registro in enumerate(proyectos, 1):
        for campo in ("nombre", "fecha_realizacion", "descripcion"):
            if not str(registro.get(campo, "")).strip():
                errores.append(f"proyectos #{indice}: falta {campo}.")
        try:
            fecha_iso(registro.get("fecha_realizacion"), f"proyectos #{indice}.fecha_realizacion")
        except ValueError as error:
            errores.append(str(error))
        if registro.get("enlace"):
            direccion = urlparse(str(registro["enlace"]))
            if direccion.scheme not in {"http", "https"} or not direccion.netloc:
                errores.append(f"proyectos #{indice}.enlace debe comenzar con http:// o https://.")
        try:
            nombre_archivo(registro.get("imagen"), f"proyectos #{indice}.imagen")
        except ValueError as error:
            errores.append(str(error))
        tecnologias = registro.get("tecnologias", [])
        if not isinstance(tecnologias, list):
            errores.append(f"proyectos #{indice}.tecnologias debe ser una lista de nombres.")
        else:
            for tecnologia in tecnologias:
                nombre, tipo_solicitado = referencia_tecnologia(tecnologia)
                disponibles = tipos_por_nombre.get(nombre, set()) & {"dura", "agil"}
                if not nombre:
                    errores.append(f"proyectos #{indice}: cada tecnología necesita un nombre.")
                elif tipo_solicitado and tipo_solicitado not in {"dura", "agil"}:
                    errores.append(f"proyectos #{indice}: '{nombre}' debe indicar tipo dura o agil.")
                elif tipo_solicitado and tipo_solicitado not in disponibles:
                    errores.append(f"proyectos #{indice}: '{nombre}' no existe con tipo {tipo_solicitado}.")
                elif not tipo_solicitado and not disponibles:
                    errores.append(f"proyectos #{indice}: '{nombre}' no coincide con una habilidad dura o ágil.")
                elif not tipo_solicitado and len(disponibles) > 1:
                    errores.append(f"proyectos #{indice}: '{nombre}' existe como dura y agil; indicá el tipo.")
    if perfil.get("foto"):
        try:
            nombre_archivo(perfil["foto"], "perfil.foto", obligatorio=True)
        except ValueError as error:
            errores.append(str(error))
    if perfil.get("cv"):
        try:
            nombre_archivo(perfil["cv"], "perfil.cv", obligatorio=True)
        except ValueError as error:
            errores.append(str(error))
        else:
            if Path(perfil["cv"]).suffix.lower() != ".pdf":
                errores.append("perfil.cv debe apuntar a un archivo PDF.")
    if errores:
        raise ValueError("\n- " + "\n- ".join(errores))


def preparar_archivos(datos):
    archivos = {}
    perfil = datos["perfil"]
    usos = []
    if perfil.get("foto"):
        usos.append((perfil["foto"], "imagen", 800))
    if perfil.get("cv"):
        usos.append((perfil["cv"], "pdf", None))
    for bloque in ("educacion", "proyectos"):
        campo = "logo" if bloque == "educacion" else "imagen"
        for registro in elementos(datos.get(bloque, {})):
            if registro.get(campo):
                usos.append((registro[campo], "imagen", 1200))
    for nombre, tipo, ancho in usos:
        clave = (nombre, tipo, ancho)
        if clave in archivos:
            continue
        ruta = DIRECTORIO_ARCHIVOS / nombre
        archivos[clave] = crear_archivo_cv(ruta) if tipo == "pdf" else crear_archivo_imagen(ruta, ancho)
    return archivos


def main():
    parser = argparse.ArgumentParser(description="Carga los datos reales del portfolio en MySQL.")
    parser.add_argument("--reemplazar", action="store_true", help="Reemplaza contenido existente; conserva el usuario administrador.")
    argumentos = parser.parse_args()
    ruta_json = DIRECTORIO_DATOS / "datos_iniciales.json"
    try:
        datos = json.loads(ruta_json.read_text(encoding="utf-8-sig"))
        validar(datos)
        archivos_preparados = preparar_archivos(datos)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise SystemExit(f"No se cargaron datos. Revisá el JSON y sus archivos:\n{error}")

    aplicacion = create_app()
    with aplicacion.app_context():
        existe_contenido = Perfil.query.first() or Proyecto.query.first() or Habilidad.query.first()
        if existe_contenido and not argumentos.reemplazar:
            raise SystemExit("Ya hay contenido en la base. Usá --reemplazar para sustituirlo.")
        db.session.rollback()
        conteos = {"redes": 0, "educacion": 0, "experiencia": 0, "habilidades": 0, "proyectos": 0, "archivos": 0}
        try:
            with db.session.begin():
                if argumentos.reemplazar:
                    db.session.execute(proyecto_habilidad.delete())
                    Proyecto.query.delete(synchronize_session=False)
                    Habilidad.query.delete(synchronize_session=False)
                    Experiencia.query.delete(synchronize_session=False)
                    Educacion.query.delete(synchronize_session=False)
                    RedSocial.query.delete(synchronize_session=False)
                    Perfil.query.delete(synchronize_session=False)
                    Archivo.query.delete(synchronize_session=False)

                archivo_map = {}
                for clave, archivo in archivos_preparados.items():
                    db.session.add(archivo)
                    db.session.flush()
                    archivo_map[clave] = archivo
                por_nombre = {}
                for (nombre, tipo, ancho), archivo in archivo_map.items():
                    por_nombre.setdefault(nombre, archivo)

                perfil_datos = datos["perfil"]
                foto = por_nombre.get(perfil_datos.get("foto"))
                cv = por_nombre.get(perfil_datos.get("cv"))
                perfil = Perfil(
                    id=1, nombre=perfil_datos["nombre"].strip(),
                    titulo=perfil_datos.get("titulo") or "Full Stack Developer Jr",
                    descripcion=perfil_datos.get("descripcion") or None,
                    email=perfil_datos.get("email") or None,
                    foto_id=foto.id if foto else None, cv_id=cv.id if cv else None,
                )
                db.session.add(perfil)
                for orden, item in enumerate(elementos(datos.get("redes_sociales", {}))):
                    db.session.add(RedSocial(perfil_id=1, nombre=item["nombre"], url=item["url"], icono=item["icono"], orden=orden))
                    conteos["redes"] += 1
                for orden, item in enumerate(elementos(datos.get("educacion", {}))):
                    logo = por_nombre.get(item.get("logo"))
                    db.session.add(Educacion(
                        institucion=item["institucion"], titulo=item["titulo"],
                        anio_inicio=int(item["anio_inicio"]),
                        anio_fin=int(item["anio_fin"]) if item.get("anio_fin") not in (None, "") else None,
                        logo_id=logo.id if logo else None, orden=orden,
                    ))
                    conteos["educacion"] += 1
                for orden, item in enumerate(elementos(datos.get("experiencia", {}))):
                    inicio = fecha_iso(item["fecha_inicio"], "fecha_inicio")
                    fin = fecha_iso(item["fecha_fin"], "fecha_fin") if item.get("fecha_fin") else None
                    db.session.add(Experiencia(
                        empresa=item["empresa"], puesto=item["puesto"], descripcion=item.get("descripcion") or None,
                        fecha_inicio=inicio, fecha_fin=fin, orden=orden,
                    ))
                    conteos["experiencia"] += 1
                habilidades_por_nombre = {}
                for item in elementos(datos.get("habilidades", {})):
                    habilidad = Habilidad(
                        nombre=item["nombre"].strip(), tipo=item["tipo"], nivel=int(item["nivel"]),
                        icono=item.get("icono") or None,
                    )
                    db.session.add(habilidad)
                    habilidades_por_nombre[(habilidad.nombre, habilidad.tipo)] = habilidad
                    conteos["habilidades"] += 1
                # Necesitamos los IDs para insertar las asociaciones explícitamente.
                db.session.flush()
                for orden, item in enumerate(elementos(datos.get("proyectos", {}))):
                    imagen = por_nombre.get(item.get("imagen"))
                    tecnologias_proyecto = []
                    for referencia in item.get("tecnologias", []):
                        nombre, tipo = referencia_tecnologia(referencia)
                        if tipo is None:
                            tipos_disponibles = [
                                candidato for candidato in ("dura", "agil")
                                if (nombre, candidato) in habilidades_por_nombre
                            ]
                            tipo = tipos_disponibles[0]
                        tecnologias_proyecto.append(habilidades_por_nombre[(nombre, tipo)])
                    proyecto = Proyecto(
                        nombre=item["nombre"], fecha_realizacion=fecha_iso(item["fecha_realizacion"], "fecha_realizacion"),
                        descripcion=item["descripcion"], enlace=item.get("enlace") or None,
                        imagen_id=imagen.id if imagen else None, orden=orden,
                    )
                    # Asignar explícitamente las entidades ORM evita que un valor
                    # mal formado del JSON llegue a la cascada de SQLAlchemy.
                    if not all(isinstance(tecnologia, Habilidad) for tecnologia in tecnologias_proyecto):
                        raise ValueError(
                            f"proyectos #{orden + 1}: cada tecnología debe coincidir con una habilidad dura o ágil existente."
                        )
                    db.session.add(proyecto)
                    db.session.flush()
                    if tecnologias_proyecto:
                        db.session.execute(
                            proyecto_habilidad.insert(),
                            [
                                {"proyecto_id": proyecto.id, "habilidad_id": tecnologia.id}
                                for tecnologia in tecnologias_proyecto
                            ],
                        )
                    conteos["proyectos"] += 1
                conteos["archivos"] = len(archivo_map)
        except Exception:
            db.session.rollback()
            raise
    resumen = ", ".join(f"{cantidad} {nombre}" for nombre, cantidad in conteos.items())
    print(f"Carga completada en una transacción: {resumen}.")


if __name__ == "__main__":
    main()
