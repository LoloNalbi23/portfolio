"""Rutas públicas, entrega de archivos y verificación de la base."""

from flask import Blueprint, abort, make_response, render_template, request
from sqlalchemy import text

from app.extensions import db
from app.models import Archivo, Educacion, Experiencia, Habilidad, Perfil, Proyecto, RedSocial

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def inicio():
    perfil = db.session.get(Perfil, 1)
    redes = RedSocial.query.order_by(RedSocial.orden, RedSocial.id).all()
    educacion = Educacion.query.order_by(Educacion.orden, Educacion.anio_inicio.desc()).all()
    experiencia = Experiencia.query.order_by(
        Experiencia.orden, Experiencia.fecha_inicio.desc(), Experiencia.id
    ).all()
    habilidades = Habilidad.query.order_by(Habilidad.tipo, Habilidad.nivel.desc(), Habilidad.nombre).all()
    proyectos = Proyecto.query.order_by(Proyecto.orden, Proyecto.fecha_realizacion.desc()).all()
    tecnologias_banner = Habilidad.query.filter(
        Habilidad.tipo == "dura", Habilidad.icono.is_not(None), Habilidad.icono != ""
    ).order_by(Habilidad.nivel.desc()).all()

    metricas = {
        "proyectos": len(proyectos),
        "tecnologias": sum(habilidad.tipo == "dura" for habilidad in habilidades),
        "idiomas": sum(habilidad.tipo == "idioma" for habilidad in habilidades),
    }
    return render_template(
        "pages/inicio.html",
        perfil=perfil,
        redes=redes,
        educacion=educacion,
        experiencia=experiencia,
        habilidades=habilidades,
        proyectos=proyectos,
        tecnologias_banner=tecnologias_banner,
        metricas=metricas,
    )


@main_bp.get("/archivo/<int:archivo_id>")
def ver_archivo(archivo_id):
    archivo = db.session.get(Archivo, archivo_id)
    if archivo is None:
        abort(404)
    descarga = request.args.get("descargar") == "1"
    respuesta = make_response(
        archivo.contenido,
        200,
        {"Content-Type": archivo.mime_type},
    )
    respuesta.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    if descarga:
        respuesta.headers.set(
            "Content-Disposition", "attachment", filename=archivo.nombre_original
        )
    else:
        respuesta.headers.set(
            "Content-Disposition", "inline", filename=archivo.nombre_original
        )
    return respuesta


@main_bp.get("/health")
def salud():
    try:
        db.session.execute(text("SELECT 1"))
        return {"estado": "ok"}, 200
    except Exception:
        db.session.rollback()
        return {"estado": "error"}, 503
