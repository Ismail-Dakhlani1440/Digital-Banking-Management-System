from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.schemas import ErrorResponse
from app.modules.users.dependencies import CurrentUser, get_user_service, require_roles
from app.modules.users.mapper import to_user_response
from app.modules.users.models import NomRole
from app.modules.users.schemas import UserCreate, UserResponse
from app.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    summary="Voir l'utilisateur courant",
    responses={
        HTTPStatus.UNAUTHORIZED: {"model": ErrorResponse, "description": "Utilisateur inconnu"},
        HTTPStatus.FORBIDDEN: {"model": ErrorResponse, "description": "Utilisateur bloqué"},
    },
)
def get_me(user: CurrentUser) -> UserResponse:
    return to_user_response(user)


@router.post(
    "",
    status_code=HTTPStatus.CREATED,
    summary="Créer un client ou un gestionnaire",
    dependencies=[Depends(require_roles(NomRole.ADMIN))],
    responses={
        HTTPStatus.UNAUTHORIZED: {"model": ErrorResponse, "description": "Utilisateur inconnu"},
        HTTPStatus.FORBIDDEN: {"model": ErrorResponse, "description": "Accès refusé"},
        HTTPStatus.CONFLICT: {"model": ErrorResponse, "description": "Email déjà utilisé"},
        HTTPStatus.UNPROCESSABLE_ENTITY: {
            "model": ErrorResponse,
            "description": "Données invalides",
        },
    },
)
def create_user(
    data: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)],
) -> UserResponse:
    return service.create_user(data)
