from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.pagination import Page
from app.core.params import IdFilter, IdPath, Pagination, Search
from app.core.schemas import error_responses
from app.modules.affectations.dependencies import get_affectation_service
from app.modules.affectations.schemas import AffectationResponse, AffectationUpdate
from app.modules.affectations.service import AffectationService
from app.modules.roles.models import NomRole
from app.modules.users.dependencies import require_roles
from app.modules.users.models import User
from app.modules.users.schemas import UserResponse, UserUpdate

router = APIRouter(prefix="/affectations", tags=["Affectations"])
clients_router = APIRouter(prefix="/clients", tags=["Clients"])

Service = Annotated[AffectationService, Depends(get_affectation_service)]
Admin = Annotated[User, Depends(require_roles(NomRole.ADMIN))]
Gestionnaire = Annotated[User, Depends(require_roles(NomRole.GESTIONNAIRE))]


@router.get(
    "",
    summary="Lister les affectations",
    responses=error_responses(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def list_affectations(
    admin: Admin, service: Service, params: Pagination, id_gestionnaire: IdFilter = None
) -> Page[AffectationResponse]:
    return service.list_affectations(params, id_gestionnaire)


@clients_router.put(
    "/{client_id}/gestionnaire",
    summary="Affecter ou réaffecter un client à un gestionnaire",
    responses=error_responses(
        HTTPStatus.NOT_FOUND, HTTPStatus.CONFLICT, HTTPStatus.UNPROCESSABLE_ENTITY
    ),
)
def assign_client(
    client_id: IdPath, data: AffectationUpdate, admin: Admin, service: Service
) -> AffectationResponse:
    return service.assign(client_id, data.id_gestionnaire)


@clients_router.get(
    "",
    summary="Lister et rechercher mes clients",
    responses=error_responses(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def list_clients(
    gestionnaire: Gestionnaire, service: Service, params: Pagination, search: Search = None
) -> Page[UserResponse]:
    return service.list_clients(gestionnaire, params, search)


@clients_router.patch(
    "/{client_id}",
    summary="Modifier un de mes clients",
    responses=error_responses(HTTPStatus.CONFLICT, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def update_client(
    client_id: IdPath, data: UserUpdate, gestionnaire: Gestionnaire, service: Service
) -> UserResponse:
    return service.update_client(gestionnaire, client_id, data)
