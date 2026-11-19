"""Formularios con validación de campos y protección CSRF."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import (
    DateField, EmailField, IntegerField, PasswordField, SelectField,
    SelectMultipleField, StringField, SubmitField, TextAreaField,
)
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, URL
from wtforms.widgets import CheckboxInput, ListWidget


class LoginForm(FlaskForm):
    username = StringField("Usuario", validators=[DataRequired(), Length(max=50)])
    password = PasswordField("Contraseña", validators=[DataRequired()])
    submit = SubmitField("Ingresar")


class PerfilForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=100)])
    titulo = StringField("Título profesional", validators=[DataRequired(), Length(max=100)])
    descripcion = TextAreaField("Acerca de mí", validators=[Optional()])
    email = EmailField("Email", validators=[Optional(), Email(), Length(max=120)])
    foto = FileField("Foto de perfil nueva", validators=[Optional()])
    cv = FileField("Currículum en PDF nuevo", validators=[Optional()])
    submit = SubmitField("Guardar perfil")


class RedSocialForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=50)])
    url = StringField("URL", validators=[DataRequired(), URL(), Length(max=255)])
    icono = StringField("Clase de ícono Font Awesome", validators=[DataRequired(), Length(max=60)])
    orden = IntegerField("Orden", validators=[DataRequired()], default=0)
    submit = SubmitField("Guardar red social")


class ProyectoForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=120)])
    fecha_realizacion = DateField("Fecha de realización", validators=[DataRequired()], format="%Y-%m-%d")
    descripcion = TextAreaField("Descripción", validators=[DataRequired()])
    enlace = StringField("Enlace de evidencia", validators=[Optional(), URL(), Length(max=255)])
    imagen = FileField("Imagen nueva", validators=[Optional()])
    tecnologias = SelectMultipleField(
        "Tecnologías utilizadas", coerce=int,
        option_widget=CheckboxInput(), widget=ListWidget(prefix_label=False),
    )
    orden = IntegerField("Orden", validators=[DataRequired()], default=0)
    submit = SubmitField("Guardar proyecto")


class HabilidadForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=60)])
    tipo = SelectField("Tipo", choices=[("dura", "Tecnología"), ("blanda", "Habilidad blanda"), ("idioma", "Idioma")], validators=[DataRequired()])
    nivel = IntegerField("Nivel (0 a 100)", validators=[DataRequired(), NumberRange(min=0, max=100)])
    icono = StringField("Clase de ícono Devicon (opcional)", validators=[Optional(), Length(max=60)])
    submit = SubmitField("Guardar habilidad")


class EducacionForm(FlaskForm):
    institucion = StringField("Institución", validators=[DataRequired(), Length(max=150)])
    titulo = StringField("Carrera o título", validators=[DataRequired(), Length(max=150)])
    anio_inicio = IntegerField("Año de inicio", validators=[DataRequired(), NumberRange(min=1900, max=2200)])
    anio_fin = IntegerField("Año de finalización (vacío si continúa)", validators=[Optional(), NumberRange(min=1900, max=2200)])
    logo = FileField("Logo nuevo (opcional)", validators=[Optional()])
    orden = IntegerField("Orden", validators=[DataRequired()], default=0)
    submit = SubmitField("Guardar educación")


class ExperienciaForm(FlaskForm):
    empresa = StringField("Empresa", validators=[DataRequired(), Length(max=150)])
    puesto = StringField("Puesto", validators=[DataRequired(), Length(max=150)])
    descripcion = TextAreaField("Descripción", validators=[Optional()])
    fecha_inicio = DateField("Fecha de inicio", validators=[DataRequired()], format="%Y-%m-%d")
    fecha_fin = DateField("Fecha de finalización (vacío si continúa)", validators=[Optional()], format="%Y-%m-%d")
    orden = IntegerField("Orden", validators=[DataRequired()], default=0)
    submit = SubmitField("Guardar experiencia")
