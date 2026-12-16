import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.users.exceptions import (
    EmailAlreadyUsedException,
    UnknownCurrentUserException,
    UserBlockedException,
)
from app.modules.users.mapper import to_user, to_user_response
from app.modules.users.models import StatutUser, User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserResponse
from app.modules.users.service import UserService

logger = logging.getLogger(__name__)


class UserServiceImpl(UserService):
    def __init__(self, session: Session, repository: UserRepository) -> None:
        self.session = session
        self.repository = repository

    def get_current_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UnknownCurrentUserException()
        if user.statut == StatutUser.BLOQUE:
            raise UserBlockedException()
        return user

    def create_user(self, data: UserCreate) -> UserResponse:
        if self.repository.email_exists(data.email):
            raise EmailAlreadyUsedException()
        user = to_user(data, self.repository.get_role(data.role))
        try:
            self.repository.add(user)
        except IntegrityError as exc:
            self.session.rollback()
            if "uq_users_email" in str(exc.orig):
                raise EmailAlreadyUsedException() from None
            raise
        response = to_user_response(user)
        self.session.commit()
        logger.info("Utilisateur %d créé avec le rôle %s", response.id, response.role)
        return response
