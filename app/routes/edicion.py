"""Operaciones CRUD del portfolio, disponibles solo al administrador."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.forms import EducacionForm, ExperienciaForm, HabilidadForm, PerfilForm, ProyectoForm, RedSocialForm
from app.models import Archivo, Educacion, Experiencia, Habilidad, Perfil, Proyecto, RedSocial
from app.services.archivos import (
    crear_archivo_cv,
    crear_archivo_imagen,
    eliminar_archivo_si_no_referenciado,
)

edicion_bp = Blueprint("edicion", __name__)


def _formulario(titulo, formulario, retorno, objeto=None):
    return render_template(
        "pages/formulario.html", titulo=titulo, form=formulario,
        retorno=retorno, objeto=objeto,
    )


def _guardar_archivo_nuevo(archivo_actual, carga, es_pdf=False, ancho_maximo=1200):
    # Al construir un formulario con obj=..., WTForms puede precargar la
    # relación Archivo (el archivo ya guardado), que no es una carga HTTP.
    if not getattr(carga, "filename", None):
        return archivo_actual
    archivo_nuevo = crear_archivo_cv(carga) if es_pdf else crear_archivo_imagen(carga, ancho_maximo)
    db.session.add(archivo_nuevo)
    db.session.flush()
    return archivo_nuevo


def _borrar_archivo_referenciado(archivo):
    if archivo is not None:
        db.session.flush()
        eliminar_archivo_si_no_referenciado(archivo)


@edicion_bp.route("/editar/perfil", methods=["GET", "POST"])
@login_required
def editar_perfil():
    perfil = db.session.get(Perfil, 1)
    if perfil is None:
        flash("No hay un perfil cargado para editar.", "error")
        return redirect(url_for("main.inicio"))
    formulario = PerfilForm(obj=perfil)
    if formulario.validate_on_submit():
        try:
            foto_anterior, cv_anterior = perfil.foto, perfil.cv
            perfil.nombre = formulario.nombre.data
            perfil.titulo = formulario.titulo.data
            perfil.descripcion = formulario.descripcion.data or None
            perfil.email = formulario.email.data or None
            foto_nueva = _guardar_archivo_nuevo(foto_anterior, formulario.foto.data, ancho_maximo=800)
            cv_nuevo = _guardar_archivo_nuevo(cv_anterior, formulario.cv.data, es_pdf=True)
            perfil.foto_id = foto_nueva.id if foto_nueva else None
            perfil.cv_id = cv_nuevo.id if cv_nuevo else None
            db.session.flush()
            _borrar_archivo_referenciado(foto_anterior)
            _borrar_archivo_referenciado(cv_anterior)
            db.session.commit()
            flash("Perfil actualizado.", "exito")
            return redirect(url_for("main.inicio", _anchor="about"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    return _formulario("Editar perfil", formulario, "#about", perfil)


@edicion_bp.route("/redes/nueva", methods=["GET", "POST"])
@login_required
def nueva_red():
    formulario = RedSocialForm()
    if formulario.validate_on_submit():
        db.session.add(RedSocial(
            nombre=formulario.nombre.data, url=formulario.url.data,
            icono=formulario.icono.data, orden=formulario.orden.data, perfil_id=1,
        ))
        db.session.commit()
        flash("Red social agregada.", "exito")
        return redirect(url_for("main.inicio", _anchor="about"))
    return _formulario("Agregar red social", formulario, "#about")


@edicion_bp.route("/redes/<int:elemento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_red(elemento_id):
    red = db.session.get(RedSocial, elemento_id) or abort(404)
    formulario = RedSocialForm(obj=red)
    if formulario.validate_on_submit():
        formulario.populate_obj(red)
        db.session.commit()
        flash("Red social actualizada.", "exito")
        return redirect(url_for("main.inicio", _anchor="about"))
    return _formulario("Editar red social", formulario, "#about", red)


@edicion_bp.post("/redes/<int:elemento_id>/borrar")
@login_required
def borrar_red(elemento_id):
    red = db.session.get(RedSocial, elemento_id) or abort(404)
    db.session.delete(red)
    db.session.commit()
    flash("Red social eliminada.", "exito")
    return redirect(url_for("main.inicio", _anchor="about"))


def _preparar_formulario_proyecto(formulario):
    tecnologias = Habilidad.query.filter(Habilidad.tipo.in_(("dura", "agil"))).order_by(
        Habilidad.tipo, Habilidad.nombre
    ).all()
    formulario.tecnologias.choices = [
        (
            habilidad.id,
            f"{habilidad.nombre} ({'Ágil' if habilidad.tipo == 'agil' else 'Tecnología'})",
        )
        for habilidad in tecnologias
    ]


@edicion_bp.route("/proyectos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_proyecto():
    formulario = ProyectoForm()
    _preparar_formulario_proyecto(formulario)
    if formulario.validate_on_submit():
        try:
            proyecto = Proyecto(
                nombre=formulario.nombre.data,
                fecha_realizacion=formulario.fecha_realizacion.data,
                descripcion=formulario.descripcion.data,
                enlace=formulario.enlace.data or None,
                orden=formulario.orden.data,
                tecnologias=Habilidad.query.filter(
                    Habilidad.id.in_(formulario.tecnologias.data), Habilidad.tipo.in_(("dura", "agil"))
                ).all(),
            )
            db.session.add(proyecto)
            if getattr(formulario.imagen.data, "filename", None):
                proyecto.imagen = _guardar_archivo_nuevo(None, formulario.imagen.data)
            db.session.commit()
            flash("Proyecto agregado.", "exito")
            return redirect(url_for("main.inicio", _anchor="projects"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    return _formulario("Agregar proyecto", formulario, "#projects")


@edicion_bp.route("/proyectos/<int:elemento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_proyecto(elemento_id):
    proyecto = db.session.get(Proyecto, elemento_id) or abort(404)
    formulario = ProyectoForm(obj=proyecto)
    _preparar_formulario_proyecto(formulario)
    if not formulario.is_submitted():
        formulario.tecnologias.data = [habilidad.id for habilidad in proyecto.tecnologias]
    if formulario.validate_on_submit():
        try:
            imagen_anterior = proyecto.imagen
            proyecto.nombre = formulario.nombre.data
            proyecto.fecha_realizacion = formulario.fecha_realizacion.data
            proyecto.descripcion = formulario.descripcion.data
            proyecto.enlace = formulario.enlace.data or None
            proyecto.orden = formulario.orden.data
            proyecto.tecnologias = Habilidad.query.filter(
                Habilidad.id.in_(formulario.tecnologias.data), Habilidad.tipo.in_(("dura", "agil"))
            ).all()
            if getattr(formulario.imagen.data, "filename", None):
                proyecto.imagen = _guardar_archivo_nuevo(imagen_anterior, formulario.imagen.data)
                db.session.flush()
                _borrar_archivo_referenciado(imagen_anterior)
            db.session.commit()
            flash("Proyecto actualizado.", "exito")
            return redirect(url_for("main.inicio", _anchor="projects"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    return _formulario("Editar proyecto", formulario, "#projects", proyecto)


@edicion_bp.post("/proyectos/<int:elemento_id>/borrar")
@login_required
def borrar_proyecto(elemento_id):
    proyecto = db.session.get(Proyecto, elemento_id) or abort(404)
    imagen = proyecto.imagen
    db.session.delete(proyecto)
    db.session.flush()
    _borrar_archivo_referenciado(imagen)
    db.session.commit()
    flash("Proyecto eliminado.", "exito")
    return redirect(url_for("main.inicio", _anchor="projects"))


@edicion_bp.route("/habilidades/nueva", methods=["GET", "POST"])
@login_required
def nueva_habilidad():
    formulario = HabilidadForm()
    if formulario.validate_on_submit():
        repetida = Habilidad.query.filter_by(
            nombre=formulario.nombre.data.strip(), tipo=formulario.tipo.data
        ).first()
        if repetida:
            formulario.nombre.errors.append("Ya existe una habilidad con ese nombre y tipo.")
            return _formulario("Agregar habilidad", formulario, "#skills")
        db.session.add(Habilidad(
            nombre=formulario.nombre.data.strip(), tipo=formulario.tipo.data,
            nivel=formulario.nivel.data, icono=formulario.icono.data or None,
        ))
        db.session.commit()
        flash("Habilidad agregada.", "exito")
        return redirect(url_for("main.inicio", _anchor="skills"))
    return _formulario("Agregar habilidad", formulario, "#skills")


@edicion_bp.route("/habilidades/<int:elemento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_habilidad(elemento_id):
    habilidad = db.session.get(Habilidad, elemento_id) or abort(404)
    formulario = HabilidadForm(obj=habilidad)
    if formulario.validate_on_submit():
        repetida = Habilidad.query.filter(
            Habilidad.nombre == formulario.nombre.data.strip(),
            Habilidad.tipo == formulario.tipo.data,
            Habilidad.id != habilidad.id,
        ).first()
        if repetida:
            formulario.nombre.errors.append("Ya existe una habilidad con ese nombre y tipo.")
            return _formulario("Editar habilidad", formulario, "#skills", habilidad)
        if formulario.tipo.data not in {"dura", "agil"} and habilidad.cantidad_proyectos:
            flash("No se puede cambiar a habilidad blanda o idioma mientras siga vinculada a proyectos.", "error")
            return _formulario("Editar habilidad", formulario, "#skills", habilidad)
        formulario.populate_obj(habilidad)
        habilidad.icono = formulario.icono.data or None
        db.session.commit()
        flash("Habilidad actualizada.", "exito")
        return redirect(url_for("main.inicio", _anchor="skills"))
    return _formulario("Editar habilidad", formulario, "#skills", habilidad)


@edicion_bp.post("/habilidades/<int:elemento_id>/borrar")
@login_required
def borrar_habilidad(elemento_id):
    habilidad = db.session.get(Habilidad, elemento_id) or abort(404)
    if habilidad.cantidad_proyectos:
        flash("No se puede borrar una tecnología que está vinculada a proyectos.", "error")
    else:
        db.session.delete(habilidad)
        db.session.commit()
        flash("Habilidad eliminada.", "exito")
    return redirect(url_for("main.inicio", _anchor="skills"))


@edicion_bp.route("/educacion/nueva", methods=["GET", "POST"])
@login_required
def nueva_educacion():
    formulario = EducacionForm()
    if formulario.validate_on_submit():
        try:
            educacion = Educacion(
                institucion=formulario.institucion.data, titulo=formulario.titulo.data,
                anio_inicio=formulario.anio_inicio.data, anio_fin=formulario.anio_fin.data,
                orden=formulario.orden.data,
            )
            if getattr(formulario.logo.data, "filename", None):
                educacion.logo = _guardar_archivo_nuevo(None, formulario.logo.data)
            db.session.add(educacion)
            if educacion.anio_fin and educacion.anio_fin < educacion.anio_inicio:
                formulario.anio_fin.errors.append("El año de finalización no puede ser anterior al de inicio.")
                db.session.rollback()
                return _formulario("Agregar formación", formulario, "#education")
            db.session.commit()
            flash("Formación agregada.", "exito")
            return redirect(url_for("main.inicio", _anchor="education"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    return _formulario("Agregar formación", formulario, "#education")


@edicion_bp.route("/educacion/<int:elemento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_educacion(elemento_id):
    educacion = db.session.get(Educacion, elemento_id) or abort(404)
    formulario = EducacionForm(obj=educacion)
    if formulario.validate_on_submit():
        if formulario.anio_fin.data and formulario.anio_fin.data < formulario.anio_inicio.data:
            formulario.anio_fin.errors.append("El año de finalización no puede ser anterior al de inicio.")
        else:
            try:
                logo_anterior = educacion.logo
                educacion.institucion = formulario.institucion.data
                educacion.titulo = formulario.titulo.data
                educacion.anio_inicio = formulario.anio_inicio.data
                educacion.anio_fin = formulario.anio_fin.data
                educacion.orden = formulario.orden.data
                if getattr(formulario.logo.data, "filename", None):
                    educacion.logo = _guardar_archivo_nuevo(logo_anterior, formulario.logo.data)
                    db.session.flush()
                    _borrar_archivo_referenciado(logo_anterior)
                db.session.commit()
                flash("Formación actualizada.", "exito")
                return redirect(url_for("main.inicio", _anchor="education"))
            except ValueError as error:
                db.session.rollback()
                flash(str(error), "error")
    return _formulario("Editar formación", formulario, "#education", educacion)


@edicion_bp.post("/educacion/<int:elemento_id>/borrar")
@login_required
def borrar_educacion(elemento_id):
    educacion = db.session.get(Educacion, elemento_id) or abort(404)
    logo = educacion.logo
    db.session.delete(educacion)
    db.session.flush()
    _borrar_archivo_referenciado(logo)
    db.session.commit()
    flash("Formación eliminada.", "exito")
    return redirect(url_for("main.inicio", _anchor="education"))


@edicion_bp.route("/experiencia/nueva", methods=["GET", "POST"])
@login_required
def nueva_experiencia():
    formulario = ExperienciaForm()
    if formulario.validate_on_submit():
        if formulario.fecha_fin.data and formulario.fecha_fin.data < formulario.fecha_inicio.data:
            formulario.fecha_fin.errors.append("La fecha de finalización no puede ser anterior al inicio.")
        else:
            nueva = Experiencia(
                empresa=formulario.empresa.data, puesto=formulario.puesto.data,
                descripcion=formulario.descripcion.data or None,
                fecha_inicio=formulario.fecha_inicio.data, fecha_fin=formulario.fecha_fin.data,
                orden=0,
            )
            existentes = _experiencias_ordenadas()
            db.session.add(nueva)
            for posicion, item in enumerate([nueva, *existentes]):
                item.orden = posicion
            db.session.commit()
            flash("Experiencia agregada.", "exito")
            return redirect(url_for("main.inicio", _anchor="experience"))
    return _formulario("Agregar experiencia", formulario, "#experience")


def _experiencias_ordenadas():
    return Experiencia.query.order_by(
        Experiencia.orden, Experiencia.fecha_inicio.desc(), Experiencia.id
    ).all()


def _guardar_orden_experiencias(experiencias):
    for posicion, item in enumerate(experiencias):
        item.orden = posicion
    db.session.commit()


@edicion_bp.route("/experiencia/<int:elemento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_experiencia(elemento_id):
    experiencia = db.session.get(Experiencia, elemento_id) or abort(404)
    formulario = ExperienciaForm(obj=experiencia)
    if formulario.validate_on_submit():
        if formulario.fecha_fin.data and formulario.fecha_fin.data < formulario.fecha_inicio.data:
            formulario.fecha_fin.errors.append("La fecha de finalización no puede ser anterior al inicio.")
        else:
            formulario.populate_obj(experiencia)
            experiencia.descripcion = formulario.descripcion.data or None
            db.session.commit()
            flash("Experiencia actualizada.", "exito")
            return redirect(url_for("main.inicio", _anchor="experience"))
    return _formulario("Editar experiencia", formulario, "#experience", experiencia)


@edicion_bp.post("/experiencia/<int:elemento_id>/mover")
@login_required
def mover_experiencia(elemento_id):
    experiencias = _experiencias_ordenadas()
    indice = next((i for i, item in enumerate(experiencias) if item.id == elemento_id), None)
    direccion = request.form.get("direccion")
    if indice is None or direccion not in {"arriba", "abajo"}:
        abort(400)
    destino = indice - 1 if direccion == "arriba" else indice + 1
    if 0 <= destino < len(experiencias):
        experiencias[indice], experiencias[destino] = experiencias[destino], experiencias[indice]
        _guardar_orden_experiencias(experiencias)
        flash("Orden de experiencia actualizado.", "exito")
    return redirect(url_for("main.inicio", _anchor="experience"))


@edicion_bp.post("/experiencia/reordenar")
@login_required
def reordenar_experiencias():
    experiencias = _experiencias_ordenadas()
    try:
        ids_enviados = [int(valor) for valor in request.form.getlist("orden_ids")]
    except (TypeError, ValueError):
        abort(400)
    ids_actuales = [item.id for item in experiencias]
    if len(ids_enviados) != len(ids_actuales) or set(ids_enviados) != set(ids_actuales):
        abort(400)
    por_id = {item.id: item for item in experiencias}
    _guardar_orden_experiencias([por_id[item_id] for item_id in ids_enviados])
    flash("Orden de experiencia actualizado.", "exito")
    return redirect(url_for("main.inicio", _anchor="experience"))


@edicion_bp.post("/experiencia/<int:elemento_id>/borrar")
@login_required
def borrar_experiencia(elemento_id):
    experiencia = db.session.get(Experiencia, elemento_id) or abort(404)
    db.session.delete(experiencia)
    db.session.commit()
    flash("Experiencia eliminada.", "exito")
    return redirect(url_for("main.inicio", _anchor="experience"))
