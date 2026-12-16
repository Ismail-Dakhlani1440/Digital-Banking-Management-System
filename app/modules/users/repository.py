from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.users.models import NomRole, Role, User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id, options=[joinedload(User.role)])

    def email_exists(self, email: str) -> bool:
        return self.session.scalar(select(User.id).where(User.email == email)) is not None

    def get_role(self, nom: NomRole) -> Role:
        return self.session.scalars(select(Role).where(Role.nom == nom)).one()

    def add(self, user: User) -> None:
        self.session.add(user)
        self.session.flush()
