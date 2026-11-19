"""Enlaces sociales mostrados en el encabezado y el pie."""

from sqlalchemy import ForeignKey, SmallInteger, String
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import EntidadBase


class RedSocial(EntidadBase):
    __tablename__ = "red_social"

    perfil_id: Mapped[int] = mapped_column(mysql.TINYINT(unsigned=True), ForeignKey("perfil.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, default=1, server_default="1")
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[str] = mapped_column(String(255), nullable=False)
    icono: Mapped[str] = mapped_column(String(60), nullable=False)
    orden: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")
    perfil = relationship("Perfil")

    def resumen(self):
        # POO: POLIMORFISMO
        return self.nombre
