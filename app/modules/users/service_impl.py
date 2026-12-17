import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.modules.roles.models import NomRole
from app.modules.roles.service import RoleService
from app.modules.users.exceptions import (
    EmailAlreadyUsedException,
    SelfBlockException,
    UnknownCurrentUserException,
    UserBlockedException,
    UserNotFoundException,
)
from app.modules.users.mapper import to_user, to_user_response
from app.modules.users.models import StatutUser, User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserResponse, UserUpdate
from app.modules.users.service import UserService

logger = logging.getLogger(__name__)


class UserServiceImpl(UserService):
    def __init__(
        self, session: Session, repository: UserRepository, role_service: RoleService
    ) -> None:
        self.session = session
        self.repository = repository
        self.role_service = role_service

    def get_current_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UnknownCurrentUserException()
        if user.statut == StatutUser.BLOQUE:
            raise UserBlockedException()
        return user

    def get_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        return user

    def list_users(
        self,
        params: PageParams,
        search: str | None,
        role: NomRole | None,
        statut: StatutUser | None,
    ) -> Page[UserResponse]:
        users, total = self.repository.get_page(params, search, role, statut)
        return Page.create([to_user_response(user) for user in users], total, params)

    def create_user(self, data: UserCreate) -> UserResponse:
        if self.repository.email_exists(data.email):
            raise EmailAlreadyUsedException()
        user = to_user(data, self.role_service.get_role(data.role))
        response = self._save(user)
        logger.info("Utilisateur %d créé avec le rôle %s", response.id, response.role)
        return response

    def update_user(self, user_id: int, data: UserUpdate) -> UserResponse:
        user = self.get_user(user_id)
        if data.email and data.email != user.email and self.repository.email_exists(data.email):
            raise EmailAlreadyUsedException()
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(user, field, value)
        response = self._save(user)
        logger.info("Utilisateur %d modifié", response.id)
        return response

    def change_statut(self, user_id: int, statut: StatutUser, admin: User) -> UserResponse:
        user = self.get_user(user_id)
        if user.id == admin.id and statut == StatutUser.BLOQUE:
            raise SelfBlockException()
        user.statut = statut
        response = self._save(user)
        logger.info("Utilisateur %d passé à %s", response.id, response.statut)
        return response

    def _save(self, user: User) -> UserResponse:
        try:
            self.repository.save(user)
        except IntegrityError as exc:
            self.session.rollback()
            if "uq_users_email" in str(exc.orig):
                raise EmailAlreadyUsedException() from None
            raise
        response = to_user_response(user)
        self.session.commit()
        return response
