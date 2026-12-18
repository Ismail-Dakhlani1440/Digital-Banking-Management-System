from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TypeTransaction(StrEnum):
    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT = "VIREMENT"


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (CheckConstraint("montant > 0", name="montant_positif"),)
    __mapper_args__ = {"polymorphic_on": "type", "polymorphic_abstract": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[TypeTransaction] = mapped_column(
        Enum(
            TypeTransaction,
            name="type_transaction",
            native_enum=False,
            create_constraint=True,
            length=20,
        )
    )
    montant: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )
    motif: Mapped[str | None] = mapped_column(String(255))


class Depot(Transaction):
    __tablename__ = "depots"
    __mapper_args__ = {"polymorphic_identity": TypeTransaction.DEPOT}

    id_transaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    id_compte: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True)


class Retrait(Transaction):
    __tablename__ = "retraits"
    __mapper_args__ = {"polymorphic_identity": TypeTransaction.RETRAIT}

    id_transaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    id_compte: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True)


class Virement(Transaction):
    __tablename__ = "virements"
    __table_args__ = (
        CheckConstraint("id_compte_source <> id_compte_destination", name="comptes_distincts"),
    )
    __mapper_args__ = {"polymorphic_identity": TypeTransaction.VIREMENT}

    id_transaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    id_compte_source: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True)
    id_compte_destination: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True)
