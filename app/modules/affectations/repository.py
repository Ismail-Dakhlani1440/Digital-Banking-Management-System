from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.pagination import PageParams, paginate
from app.core.search import matches_keywords
from app.modules.affectations.models import Affectation
from app.modules.comptes.models import Compte
from app.modules.users.models import User

SORTABLE = {
    "id": Affectation.id,
    "id_client": Affectation.id_client,
    "id_gestionnaire": Affectation.id_gestionnaire,
    "date_affectation": Affectation.date_affectation,
}

CLIENT_SORTABLE = {
    "id": User.id,
    "nom": User.nom,
    "prenom": User.prenom,
    "email": User.email,
    "statut": User.statut,
}


class AffectationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_client(self, client_id: int) -> Affectation | None:
        return self.session.scalar(select(Affectation).where(Affectation.id_client == client_id))

    def get_page(
        self, params: PageParams, gestionnaire_id: int | None = None
    ) -> tuple[Sequence[Affectation], int]:
        statement = select(Affectation)
        if gestionnaire_id:
            statement = statement.where(Affectation.id_gestionnaire == gestionnaire_id)
        return paginate(self.session, statement, params, SORTABLE)

    def get_client_ids(self, gestionnaire_id: int) -> Sequence[int]:
        return self.session.scalars(
            select(Affectation.id_client).where(Affectation.id_gestionnaire == gestionnaire_id)
        ).all()

    def get_clients_page(
        self, params: PageParams, gestionnaire_id: int, search: str | None = None
    ) -> tuple[Sequence[User], int]:
        statement = (
            select(User)
            .join(Affectation, Affectation.id_client == User.id)
            .where(Affectation.id_gestionnaire == gestionnaire_id)
            .options(joinedload(User.role))
        )
        if search:
            compte_owners = select(Compte.id_user).where(
                matches_keywords(search, Compte.numero_compte)
            )
            statement = statement.where(
                or_(
                    matches_keywords(search, User.nom, User.prenom, User.email),
                    User.id.in_(compte_owners),
                )
            )
        return paginate(self.session, statement, params, CLIENT_SORTABLE)

    def save(self, affectation: Affectation) -> None:
        self.session.add(affectation)
        self.session.flush()
