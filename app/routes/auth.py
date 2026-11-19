"""Inicio y cierre de sesión para el único usuario administrador."""

from urllib.parse import urljoin, urlparse

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.forms import LoginForm
from app.models import Usuario

auth_bp = Blueprint("auth", __name__)


def _destino_seguro(direccion):
    if not direccion:
        return None
    referencia = urlparse(urljoin(request.host_url, direccion))
    origen = urlparse(request.host_url)
    if referencia.scheme in {"http", "https"} and referencia.netloc == origen.netloc:
        return direccion
    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.inicio"))
    formulario = LoginForm()
    if formulario.validate_on_submit():
        usuario = Usuario.query.filter_by(username=formulario.username.data).first()
        if usuario and usuario.verificar_password(formulario.password.data):
            login_user(usuario)
            flash("Sesión iniciada.", "exito")
            return redirect(_destino_seguro(request.args.get("next")) or url_for("main.inicio"))
        flash("Usuario o contraseña incorrectos", "error")
    return render_template("pages/login.html", form=formulario)


@auth_bp.post("/logout")
def logout():
    if current_user.is_authenticated:
        logout_user()
        flash("Sesión cerrada.", "exito")
    return redirect(url_for("main.inicio"))
