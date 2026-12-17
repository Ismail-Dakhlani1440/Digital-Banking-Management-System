from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.roles.models import Role


class StatutUser(StrEnum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    statut: Mapped[StatutUser] = mapped_column(
        Enum(StatutUser, name="statut_user", native_enum=False, create_constraint=True, length=20),
        default=StatutUser.ACTIF,
    )
    id_role: Mapped[int] = mapped_column(ForeignKey("roles.id"))

    role: Mapped[Role] = relationship()
