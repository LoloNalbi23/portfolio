"""Entidad común para los modelos con clave primaria numérica."""

from app.extensions import db
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column


class EntidadBase(db.Model):
    __abstract__ = True

    # POO: ABSTRACCIÓN
    # La clase define operaciones comunes sin representar una tabla concreta.
    id: Mapped[int] = mapped_column(mysql.INTEGER(unsigned=True), primary_key=True, autoincrement=True)

    def to_dict(self):
        """Devuelve los campos simples de la entidad para uso interno."""
        return {
            propiedad.key: getattr(self, propiedad.key)
            for propiedad in self.__mapper__.column_attrs
            if not propiedad.key.startswith("_")
        }

    def resumen(self):
        """Contrato que las entidades concretas implementan a su manera."""
        raise NotImplementedError("Cada entidad concreta define su propio resumen.")
