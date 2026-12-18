from collections.abc import Collection, Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.pagination import PageParams, paginate
from app.core.search import matches_keywords
from app.modules.comptes.models import Compte, StatutCompte, TypeCompte
from app.modules.users.models import User

SORTABLE = {
    "id": Compte.id,
    "numero_compte": Compte.numero_compte,
    "type_compte": Compte.type_compte,
    "statut": Compte.statut,
    "solde": Compte.solde,
    "date_ouverture": Compte.date_ouverture,
}


class CompteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, compte_id: int) -> Compte | None:
        return self.session.get(Compte, compte_id)

    def get_for_update(self, compte_id: int, client_id: int) -> Compte | None:
        statement = (
            select(Compte)
            .where(Compte.id == compte_id, Compte.id_user == client_id)
            .with_for_update()
        )
        return self.session.scalar(statement)

    def get_ids(self, owner_ids: Collection[int]) -> Sequence[int]:
        return self.session.scalars(select(Compte.id).where(Compte.id_user.in_(owner_ids))).all()

    def get_page(
        self,
        params: PageParams,
        owner_ids: Collection[int] | None,
        search: str | None = None,
        type_compte: TypeCompte | None = None,
        statut: StatutCompte | None = None,
        client_id: int | None = None,
    ) -> tuple[Sequence[Compte], int]:
        statement = select(Compte).join(User, User.id == Compte.id_user)
        if owner_ids is not None:
            statement = statement.where(Compte.id_user.in_(owner_ids))
        if search:
            statement = statement.where(
                matches_keywords(search, Compte.numero_compte, User.nom, User.prenom, User.email)
            )
        if type_compte:
            statement = statement.where(Compte.type_compte == type_compte)
        if statut:
            statement = statement.where(Compte.statut == statut)
        if client_id:
            statement = statement.where(Compte.id_user == client_id)
        return paginate(self.session, statement, params, SORTABLE)

    def type_exists(self, client_id: int, type_compte: TypeCompte) -> bool:
        statement = select(Compte.id).where(
            Compte.id_user == client_id, Compte.type_compte == type_compte
        )
        return self.session.scalar(statement) is not None

    def numero_exists(self, numero_compte: str) -> bool:
        statement = select(Compte.id).where(Compte.numero_compte == numero_compte)
        return self.session.scalar(statement) is not None

    def save(self, compte: Compte) -> None:
        self.session.add(compte)
        self.session.flush()
