from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, contains_eager, joinedload

from app.core.pagination import PageParams, paginate
from app.core.search import matches_keywords
from app.modules.users.models import NomRole, Role, StatutUser, User

SORTABLE = {
    "id": User.id,
    "nom": User.nom,
    "prenom": User.prenom,
    "email": User.email,
    "statut": User.statut,
}


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id, options=[joinedload(User.role)])

    def get_page(
        self,
        params: PageParams,
        search: str | None = None,
        role: NomRole | None = None,
        statut: StatutUser | None = None,
    ) -> tuple[Sequence[User], int]:
        statement = select(User).join(User.role).options(contains_eager(User.role))
        if search:
            statement = statement.where(
                matches_keywords(search, User.nom, User.prenom, User.email)
            )
        if role:
            statement = statement.where(Role.nom == role)
        if statut:
            statement = statement.where(User.statut == statut)
        return paginate(self.session, statement, params, SORTABLE)

    def email_exists(self, email: str) -> bool:
        return self.session.scalar(select(User.id).where(User.email == email)) is not None

    def get_role(self, nom: NomRole) -> Role:
        return self.session.scalars(select(Role).where(Role.nom == nom)).one()

    def get_roles(self) -> Sequence[Role]:
        return self.session.scalars(select(Role).order_by(Role.id)).all()

    def save(self, user: User) -> None:
        self.session.add(user)
        self.session.flush()
