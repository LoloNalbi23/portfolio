"""Fila única con los datos visibles en el encabezado y la presentación."""

from sqlalchemy import CheckConstraint, ForeignKey, SmallInteger, String, Text
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.archivo import Archivo


class Perfil(db.Model):
    __tablename__ = "perfil"
    __table_args__ = (CheckConstraint("id = 1", name="ck_perfil_unico"),)

    id: Mapped[int] = mapped_column(mysql.TINYINT(unsigned=True), primary_key=True, default=1, server_default="1")
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    titulo: Mapped[str] = mapped_column(String(100), nullable=False, server_default="Full Stack Developer Jr")
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    foto_id: Mapped[int | None] = mapped_column(mysql.INTEGER(unsigned=True), ForeignKey("archivo.id", ondelete="SET NULL", onupdate="CASCADE"))
    cv_id: Mapped[int | None] = mapped_column(mysql.INTEGER(unsigned=True), ForeignKey("archivo.id", ondelete="SET NULL", onupdate="CASCADE"))
    foto: Mapped[Archivo | None] = relationship(foreign_keys=[foto_id])
    cv: Mapped[Archivo | None] = relationship(foreign_keys=[cv_id])
