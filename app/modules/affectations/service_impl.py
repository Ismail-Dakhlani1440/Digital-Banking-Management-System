import logging
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.modules.affectations.exceptions import (
    AffectationConflictException,
    ClientNotAssignedException,
    GestionnaireBlockedException,
    NotAClientException,
    NotAGestionnaireException,
)
from app.modules.affectations.mapper import to_affectation_response
from app.modules.affectations.models import Affectation
from app.modules.affectations.repository import AffectationRepository
from app.modules.affectations.schemas import AffectationResponse
from app.modules.affectations.service import AffectationService
from app.modules.roles.models import NomRole
from app.modules.users.mapper import to_user_response
from app.modules.users.models import StatutUser, User
from app.modules.users.schemas import UserResponse, UserUpdate
from app.modules.users.service import UserService

logger = logging.getLogger(__name__)


class AffectationServiceImpl(AffectationService):
    def __init__(
        self, session: Session, repository: AffectationRepository, user_service: UserService
    ) -> None:
        self.session = session
        self.repository = repository
        self.user_service = user_service

    def assign(self, client_id: int, gestionnaire_id: int) -> AffectationResponse:
        client = self.user_service.get_user(client_id)
        if client.role.nom != NomRole.CLIENT:
            raise NotAClientException()
        gestionnaire = self.user_service.get_user(gestionnaire_id)
        if gestionnaire.role.nom != NomRole.GESTIONNAIRE:
            raise NotAGestionnaireException()
        if gestionnaire.statut == StatutUser.BLOQUE:
            raise GestionnaireBlockedException()

        affectation = self.repository.get_by_client(client_id)
        if affectation is None:
            affectation = Affectation(id_client=client_id, id_gestionnaire=gestionnaire_id)
        elif affectation.id_gestionnaire != gestionnaire_id:
            affectation.id_gestionnaire = gestionnaire_id
            affectation.date_affectation = datetime.now(UTC)

        try:
            self.repository.save(affectation)
        except IntegrityError as exc:
            self.session.rollback()
            if "uq_affectations_id_client" in str(exc.orig):
                raise AffectationConflictException() from None
            raise
        response = to_affectation_response(affectation)
        self.session.commit()
        logger.info("Client %d affecté au gestionnaire %d", client_id, gestionnaire_id)
        return response

    def list_affectations(
        self, params: PageParams, gestionnaire_id: int | None
    ) -> Page[AffectationResponse]:
        affectations, total = self.repository.get_page(params, gestionnaire_id)
        items = [to_affectation_response(affectation) for affectation in affectations]
        return Page.create(items, total, params)

    def list_clients(
        self, gestionnaire: User, params: PageParams, search: str | None
    ) -> Page[UserResponse]:
        clients, total = self.repository.get_clients_page(params, gestionnaire.id, search)
        return Page.create([to_user_response(client) for client in clients], total, params)

    def update_client(
        self, gestionnaire: User, client_id: int, data: UserUpdate
    ) -> UserResponse:
        self.check_assigned(gestionnaire, client_id)
        return self.user_service.update_user(client_id, data)

    def get_client_ids(self, gestionnaire: User) -> Sequence[int]:
        return self.repository.get_client_ids(gestionnaire.id)

    def check_assigned(self, gestionnaire: User, client_id: int) -> None:
        affectation = self.repository.get_by_client(client_id)
        if affectation is None or affectation.id_gestionnaire != gestionnaire.id:
            raise ClientNotAssignedException()
