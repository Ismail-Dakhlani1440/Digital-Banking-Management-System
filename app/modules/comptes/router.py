from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.pagination import Page
from app.core.params import IdFilter, IdPath, Pagination, Search
from app.core.schemas import error_responses
from app.modules.comptes.dependencies import get_compte_service
from app.modules.comptes.models import StatutCompte, TypeCompte
from app.modules.comptes.schemas import CompteCreate, CompteResponse, CompteStatutUpdate
from app.modules.comptes.service import CompteService
from app.modules.roles.models import NomRole
from app.modules.users.dependencies import CurrentUser, require_roles
from app.modules.users.models import User

router = APIRouter(prefix="/comptes", tags=["Comptes"])

Service = Annotated[CompteService, Depends(get_compte_service)]
Gestionnaire = Annotated[User, Depends(require_roles(NomRole.GESTIONNAIRE))]


@router.get(
    "",
    summary="Lister et rechercher les comptes accessibles",
    responses=error_responses(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def list_comptes(
    user: CurrentUser,
    service: Service,
    params: Pagination,
    search: Search = None,
    type_compte: TypeCompte | None = None,
    statut: StatutCompte | None = None,
    id_client: IdFilter = None,
) -> Page[CompteResponse]:
    return service.list_comptes(user, params, search, type_compte, statut, id_client)


@router.get(
    "/{compte_id}",
    summary="Voir un compte et son solde",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def get_compte(compte_id: IdPath, user: CurrentUser, service: Service) -> CompteResponse:
    return service.get_compte(user, compte_id)


@router.post(
    "",
    status_code=HTTPStatus.CREATED,
    summary="Ouvrir un compte pour un de mes clients",
    responses=error_responses(HTTPStatus.CONFLICT, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def open_compte(
    data: CompteCreate, gestionnaire: Gestionnaire, service: Service
) -> CompteResponse:
    return service.open_compte(gestionnaire, data)


@router.patch(
    "/{compte_id}/statut",
    summary="Bloquer ou débloquer un compte",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def change_statut(
    compte_id: IdPath, data: CompteStatutUpdate, gestionnaire: Gestionnaire, service: Service
) -> CompteResponse:
    return service.change_statut(gestionnaire, compte_id, data.statut)
