"""Habilidades y los idiomas que se visualizan en anillos."""

from sqlalchemy import CheckConstraint, Enum, String, UniqueConstraint, func
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import EntidadBase


class Habilidad(EntidadBase):
    __tablename__ = "habilidad"
    __table_args__ = (
        UniqueConstraint("nombre", "tipo", name="uq_habilidad_nombre_tipo"),
        CheckConstraint("nivel BETWEEN 0 AND 100", name="ck_habilidad_nivel"),
    )

    nombre: Mapped[str] = mapped_column(String(60), nullable=False)
    tipo: Mapped[str] = mapped_column(
        Enum("dura", "agil", "blanda", "idioma", name="tipo_habilidad"), nullable=False
    )
    nivel: Mapped[int] = mapped_column(mysql.TINYINT(unsigned=True), nullable=False, default=0, server_default="0")
    icono: Mapped[str | None] = mapped_column(String(60), nullable=True)

    @property
    def cantidad_proyectos(self):
        from app.models.proyecto import Proyecto, proyecto_habilidad

        return db.session.query(func.count(proyecto_habilidad.c.proyecto_id)).join(
            Proyecto, Proyecto.id == proyecto_habilidad.c.proyecto_id
        ).filter(proyecto_habilidad.c.habilidad_id == self.id).scalar() or 0

    def resumen(self):
        # POO: POLIMORFISMO
        return f"{self.nombre} ({self.nivel}%)"
