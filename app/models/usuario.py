"""Usuario administrador; no existe registro público."""

from flask_login import UserMixin
from sqlalchemy import String, func
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

from app.models.base import EntidadBase


class Usuario(UserMixin, EntidadBase):
    __tablename__ = "usuario"

    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    # POO: ENCAPSULAMIENTO
    # El hash queda en el atributo privado y nunca se expone como contraseña.
    _password_hash: Mapped[str] = mapped_column("password_hash", String(255), nullable=False)
    creado_en: Mapped[object] = mapped_column(mysql.TIMESTAMP, nullable=False, server_default=func.current_timestamp())

    @property
    def password(self):
        raise AttributeError("La contraseña original no se puede leer.")

    @password.setter
    def password(self, clave):
        if not clave:
            raise ValueError("La contraseña no puede estar vacía.")
        self._password_hash = generate_password_hash(clave)

    def verificar_password(self, clave):
        return check_password_hash(self._password_hash, clave)

    def resumen(self):
        # POO: POLIMORFISMO
        return self.username
