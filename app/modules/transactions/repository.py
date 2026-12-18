from collections.abc import Collection, Sequence
from datetime import datetime
from decimal import Decimal

from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.orm import Session, with_polymorphic

from app.core.pagination import PageParams, paginate
from app.modules.transactions.models import (
    Depot,
    Retrait,
    Transaction,
    TypeTransaction,
    Virement,
)

HISTORIQUE = with_polymorphic(Transaction, [Depot, Retrait, Virement])

SORTABLE = {
    "id": HISTORIQUE.id,
    "type": HISTORIQUE.type,
    "montant": HISTORIQUE.montant,
    "date": HISTORIQUE.date,
}


def concerns_comptes(compte_ids: Collection[int]) -> ColumnElement[bool]:
    return or_(
        HISTORIQUE.Depot.id_compte.in_(compte_ids),
        HISTORIQUE.Retrait.id_compte.in_(compte_ids),
        HISTORIQUE.Virement.id_compte_source.in_(compte_ids),
        HISTORIQUE.Virement.id_compte_destination.in_(compte_ids),
    )


class TransactionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_page(
        self,
        params: PageParams,
        accessible_ids: Collection[int] | None,
        type_transaction: TypeTransaction | None,
        compte_id: int | None,
        debut: datetime | None,
        fin: datetime | None,
        montant_min: Decimal | None,
        montant_max: Decimal | None,
    ) -> tuple[Sequence[Transaction], int]:
        statement = select(HISTORIQUE)
        if accessible_ids is not None:
            statement = statement.where(concerns_comptes(accessible_ids))
        if type_transaction:
            statement = statement.where(HISTORIQUE.type == type_transaction)
        if compte_id:
            statement = statement.where(concerns_comptes([compte_id]))
        if debut:
            statement = statement.where(HISTORIQUE.date >= debut)
        if fin:
            statement = statement.where(HISTORIQUE.date <= fin)
        if montant_min is not None:
            statement = statement.where(HISTORIQUE.montant >= montant_min)
        if montant_max is not None:
            statement = statement.where(HISTORIQUE.montant <= montant_max)
        return paginate(self.session, statement, params, SORTABLE)

    def get_total_retraits(self, compte_id: int, depuis: datetime) -> Decimal:
        statement = (
            select(func.sum(Retrait.montant))
            .select_from(Retrait)
            .where(Retrait.id_compte == compte_id, Retrait.date >= depuis)
        )
        return self.session.scalar(statement) or Decimal("0.00")

    def save(self, transaction: Transaction) -> None:
        self.session.add(transaction)
        self.session.flush()
