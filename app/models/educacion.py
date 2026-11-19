"""Formación académica, cursos y certificaciones."""

from sqlalchemy import CheckConstraint, ForeignKey, SmallInteger, String
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import EntidadBase


class Educacion(EntidadBase):
    __tablename__ = "educacion"
    __table_args__ = (CheckConstraint("anio_fin IS NULL OR anio_fin >= anio_inicio", name="ck_educacion_anios"),)

    institucion: Mapped[str] = mapped_column(String(150), nullable=False)
    titulo: Mapped[str] = mapped_column(String(150), nullable=False)
    anio_inicio: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    anio_fin: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    logo_id: Mapped[int | None] = mapped_column(mysql.INTEGER(unsigned=True), ForeignKey("archivo.id", ondelete="SET NULL", onupdate="CASCADE"))
    orden: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")
    logo = relationship("Archivo")

    def resumen(self):
        # POO: POLIMORFISMO
        return f"{self.titulo} · {self.institucion}"
