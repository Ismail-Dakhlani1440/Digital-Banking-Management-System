from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.pagination import Page
from app.core.params import Pagination
from app.core.schemas import error_responses
from app.modules.roles.models import NomRole
from app.modules.transactions.dependencies import get_transaction_service
from app.modules.transactions.schemas import (
    OperationCreate,
    TransactionFilters,
    TransactionResponse,
    VirementCreate,
)
from app.modules.transactions.service import TransactionService
from app.modules.users.dependencies import CurrentUser, require_roles
from app.modules.users.models import User

router = APIRouter(prefix="/transactions", tags=["Transactions"])

Service = Annotated[TransactionService, Depends(get_transaction_service)]
Client = Annotated[User, Depends(require_roles(NomRole.CLIENT))]
Filters = Annotated[TransactionFilters, Depends()]


@router.get(
    "",
    summary="Consulter et filtrer l'historique des transactions accessibles",
    responses=error_responses(HTTPStatus.BAD_REQUEST, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def list_transactions(
    user: CurrentUser, service: Service, params: Pagination, filters: Filters
) -> Page[TransactionResponse]:
    return service.list_transactions(user, params, filters)


@router.post(
    "/depots",
    status_code=HTTPStatus.CREATED,
    summary="Déposer de l'argent sur un de mes comptes",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def deposit(data: OperationCreate, client: Client, service: Service) -> TransactionResponse:
    return service.deposit(client, data)


@router.post(
    "/retraits",
    status_code=HTTPStatus.CREATED,
    summary="Retirer de l'argent d'un de mes comptes",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def withdraw(data: OperationCreate, client: Client, service: Service) -> TransactionResponse:
    return service.withdraw(client, data)


@router.post(
    "/virements",
    status_code=HTTPStatus.CREATED,
    summary="Faire un virement entre mes comptes",
    responses=error_responses(HTTPStatus.NOT_FOUND, HTTPStatus.UNPROCESSABLE_ENTITY),
)
def transfer(data: VirementCreate, client: Client, service: Service) -> TransactionResponse:
    return service.transfer(client, data)
