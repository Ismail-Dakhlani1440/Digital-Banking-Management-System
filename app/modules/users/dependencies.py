from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.params import MAX_ID
from app.modules.roles.dependencies import get_role_service
from app.modules.roles.models import NomRole
from app.modules.roles.service import RoleService
from app.modules.users.exceptions import RoleNotAllowedException, UnknownCurrentUserException
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService
from app.modules.users.service_impl import UserServiceImpl

user_id_header = APIKeyHeader(
    name="X-User-Id",
    scheme_name="Utilisateur courant",
    description="Identifiant de l'utilisateur qui effectue la requête.",
    auto_error=False,
)


def get_user_repository(session: Annotated[Session, Depends(get_db)]) -> UserRepository:
    return UserRepository(session)


def get_user_service(
    session: Annotated[Session, Depends(get_db)],
    repository: Annotated[UserRepository, Depends(get_user_repository)],
    role_service: Annotated[RoleService, Depends(get_role_service)],
) -> UserService:
    return UserServiceImpl(session, repository, role_service)


def get_current_user(
    header: Annotated[str | None, Depends(user_id_header)],
    service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    try:
        user_id = int(header or "")
    except ValueError:
        raise UnknownCurrentUserException() from None
    if not 1 <= user_id <= MAX_ID:
        raise UnknownCurrentUserException()
    return service.get_current_user(user_id)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: NomRole) -> Callable[[User], User]:
    def check_role(user: CurrentUser) -> User:
        if user.role.nom not in roles:
            raise RoleNotAllowedException()
        return user

    return check_role
