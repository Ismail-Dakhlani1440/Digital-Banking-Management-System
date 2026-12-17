from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TypeCompte(StrEnum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


class StatutCompte(StrEnum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class Compte(Base):
    __tablename__ = "comptes"
    __table_args__ = (
        UniqueConstraint("id_user", "type_compte"),
        CheckConstraint("solde >= 0", name="solde_positif"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    numero_compte: Mapped[str] = mapped_column(String(16), unique=True)
    solde: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    type_compte: Mapped[TypeCompte] = mapped_column(
        Enum(TypeCompte, name="type_compte", native_enum=False, create_constraint=True, length=20)
    )
    statut: Mapped[StatutCompte] = mapped_column(
        Enum(
            StatutCompte, name="statut_compte", native_enum=False, create_constraint=True, length=20
        ),
        default=StatutCompte.ACTIF,
    )
    date_ouverture: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    id_user: Mapped[int] = mapped_column(ForeignKey("users.id"))
