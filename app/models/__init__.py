"""Modelos ORM que corresponden al esquema MySQL de docs/schema.sql."""

from app.models.archivo import Archivo
from app.models.educacion import Educacion
from app.models.experiencia import Experiencia
from app.models.habilidad import Habilidad
from app.models.perfil import Perfil
from app.models.proyecto import Proyecto, proyecto_habilidad
from app.models.red_social import RedSocial
from app.models.usuario import Usuario

__all__ = [
    "Archivo", "Educacion", "Experiencia", "Habilidad", "Perfil",
    "Proyecto", "RedSocial", "Usuario", "proyecto_habilidad",
]
