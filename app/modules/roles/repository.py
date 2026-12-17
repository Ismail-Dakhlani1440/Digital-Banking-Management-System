from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.roles.models import NomRole, Role


class RoleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_all(self) -> Sequence[Role]:
        return self.session.scalars(select(Role).order_by(Role.id)).all()

    def get_by_nom(self, nom: NomRole) -> Role | None:
        return self.session.scalar(select(Role).where(Role.nom == nom))
