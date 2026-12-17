from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.pagination import Page
from app.core.params import IdPath, Pagination, Search
from app.core.schemas import error_responses
from app.modules.users.dependencies import CurrentUser, get_user_service, require_roles
from app.modules.users.mapper import to_user_response
from app.modules.users.models import NomRole, StatutUser, User
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse, UserStatutUpdate
from app.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["Users"])
roles_router = APIRouter(prefix="/roles", tags=["Roles"])

Service = Annotated[UserService, Depends(get_user_service)]
Admin = Annotated[User, Depends(require_roles(NomRole.ADMIN))]


@roles_router.get("", summary="Lister les rôles", responses=error_responses())
def list_roles(admin: Admin, service: Service) -> list[RoleResponse]:
    return service.list_roles()


@router.get("/me", summary="Voir l'utilisateur courant", responses=error_responses())
def get_me(user: CurrentUser) -> UserResponse:
    return to_user_response(user)


@router.get(
    "",
    summary="Lister, rechercher et filtrer les utilisateurs",
    responses=error_responses(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def list_users(
    admin: Admin,
    service: Service,
    params: Pagination,
    search: Search = None,
    role: NomRole | None = None,
    statut: StatutUser | None = None,
) -> Page[UserResponse]:
    return service.list_users(params, search, role, statut)


@router.post(
    "",
    status_code=HTTPStatus.CREATED,
    summary="Créer un client ou un gestionnaire",
    responses=error_responses(HTTPStatus.CONFLICT, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def create_user(data: UserCreate, admin: Admin, service: Service) -> UserResponse:
    return service.create_user(data)


@router.patch(
    "/{user_id}/statut",
    summary="Bloquer ou débloquer un utilisateur",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def change_statut(
    user_id: IdPath, data: UserStatutUpdate, admin: Admin, service: Service
) -> UserResponse:
    return service.change_statut(user_id, data.statut, admin)
