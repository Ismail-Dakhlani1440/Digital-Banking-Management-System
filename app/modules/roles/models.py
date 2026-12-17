from enum import StrEnum

from sqlalchemy import Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class NomRole(StrEnum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[NomRole] = mapped_column(
        Enum(NomRole, name="nom_role", native_enum=False, create_constraint=True, length=20),
        unique=True,
    )
