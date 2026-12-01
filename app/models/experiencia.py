"""Experiencia laboral, ordenada desde la aplicación y con lista opcional."""

from sqlalchemy import CheckConstraint, Date, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import EntidadBase


class Experiencia(EntidadBase):
    __tablename__ = "experiencia"
    __table_args__ = (CheckConstraint("fecha_fin IS NULL OR fecha_fin >= fecha_inicio", name="ck_experiencia_fechas"),)

    empresa: Mapped[str] = mapped_column(String(150), nullable=False)
    puesto: Mapped[str] = mapped_column(String(150), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_inicio: Mapped[object] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[object | None] = mapped_column(Date, nullable=True)
    orden: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")

    def resumen(self):
        # POO: POLIMORFISMO
        return f"{self.puesto} · {self.empresa}"
