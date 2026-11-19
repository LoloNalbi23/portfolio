"""Binarios procesados guardados en MySQL para sobrevivir al disco efímero."""

from sqlalchemy import LargeBinary, String, func
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db


class Archivo(db.Model):
    __tablename__ = "archivo"

    id: Mapped[int] = mapped_column(mysql.INTEGER(unsigned=True), primary_key=True, autoincrement=True)
    nombre_original: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    tamano: Mapped[int] = mapped_column(mysql.INTEGER(unsigned=True), nullable=False)
    contenido: Mapped[bytes] = mapped_column(
        LargeBinary().with_variant(mysql.MEDIUMBLOB(), "mysql"), nullable=False, deferred=True
    )
    subido_en: Mapped[object] = mapped_column(mysql.TIMESTAMP, nullable=False, server_default=func.current_timestamp())
