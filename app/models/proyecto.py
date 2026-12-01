"""Proyectos y relación muchos a muchos con tecnologías y herramientas ágiles."""

from sqlalchemy import Column, ForeignKey, SmallInteger, String, Table, Text, Date
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import EntidadBase

proyecto_habilidad = Table(
    "proyecto_habilidad",
    db.metadata,
    Column("proyecto_id", mysql.INTEGER(unsigned=True), ForeignKey("proyecto.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True),
    Column("habilidad_id", mysql.INTEGER(unsigned=True), ForeignKey("habilidad.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True),
)


# POO: HERENCIA
class Proyecto(EntidadBase):
    __tablename__ = "proyecto"

    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_realizacion: Mapped[object] = mapped_column(Date, nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    enlace: Mapped[str | None] = mapped_column(String(255), nullable=True)
    imagen_id: Mapped[int | None] = mapped_column(mysql.INTEGER(unsigned=True), ForeignKey("archivo.id", ondelete="SET NULL", onupdate="CASCADE"))
    orden: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")
    imagen = relationship("Archivo")
    tecnologias: Mapped[list["Habilidad"]] = relationship(
        "Habilidad", secondary=proyecto_habilidad, lazy="selectin", uselist=True
    )

    def resumen(self):
        # POO: POLIMORFISMO
        return self.nombre
