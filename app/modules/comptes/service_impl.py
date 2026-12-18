import logging
import secrets
from collections.abc import Collection, Sequence
from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.modules.affectations.service import AffectationService
from app.modules.comptes.exceptions import (
    CompteAlreadyExistsException,
    CompteBlockedException,
    CompteNotFoundException,
    InsufficientBalanceException,
    MaximumBalanceException,
)
from app.modules.comptes.mapper import to_compte, to_compte_response
from app.modules.comptes.models import Compte, StatutCompte, TypeCompte
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.schemas import CompteCreate, CompteResponse
from app.modules.comptes.service import CompteService
from app.modules.roles.models import NomRole
from app.modules.users.models import User

logger = logging.getLogger(__name__)

LONGUEUR_NUMERO = 16
SOLDE_MAXIMUM = Decimal("9999999999.99")


class CompteServiceImpl(CompteService):
    def __init__(
        self,
        session: Session,
        repository: CompteRepository,
        affectation_service: AffectationService,
    ) -> None:
        self.session = session
        self.repository = repository
        self.affectation_service = affectation_service

    def open_compte(self, gestionnaire: User, data: CompteCreate) -> CompteResponse:
        self.affectation_service.check_assigned(gestionnaire, data.id_client)
        if self.repository.type_exists(data.id_client, data.type_compte):
            raise CompteAlreadyExistsException()
        compte = to_compte(data, self._generate_numero())
        try:
            self.repository.save(compte)
        except IntegrityError as exc:
            self.session.rollback()
            if "uq_comptes_id_user" in str(exc.orig):
                raise CompteAlreadyExistsException() from None
            raise
        response = to_compte_response(compte)
        self.session.commit()
        logger.info("Compte %s %d ouvert", response.type_compte, response.id)
        return response

    def change_statut(
        self, gestionnaire: User, compte_id: int, statut: StatutCompte
    ) -> CompteResponse:
        compte = self._get_accessible(gestionnaire, compte_id)
        compte.statut = statut
        self.repository.save(compte)
        response = to_compte_response(compte)
        self.session.commit()
        logger.info("Compte %d passé à %s", response.id, response.statut)
        return response

    def get_compte(self, user: User, compte_id: int) -> CompteResponse:
        return to_compte_response(self._get_accessible(user, compte_id))

    def list_comptes(
        self,
        user: User,
        params: PageParams,
        search: str | None,
        type_compte: TypeCompte | None,
        statut: StatutCompte | None,
        client_id: int | None,
    ) -> Page[CompteResponse]:
        comptes, total = self.repository.get_page(
            params, self._get_owner_ids(user), search, type_compte, statut, client_id
        )
        return Page.create([to_compte_response(compte) for compte in comptes], total, params)

    def get_accessible_ids(self, user: User) -> Sequence[int] | None:
        owner_ids = self._get_owner_ids(user)
        return None if owner_ids is None else self.repository.get_ids(owner_ids)

    def lock_compte(self, client: User, compte_id: int) -> Compte:
        compte = self.repository.get_for_update(compte_id, client.id)
        if compte is None:
            raise CompteNotFoundException()
        if compte.statut == StatutCompte.BLOQUE:
            raise CompteBlockedException(compte.numero_compte)
        return compte

    def credit(self, compte: Compte, montant: Decimal) -> None:
        if compte.solde + montant > SOLDE_MAXIMUM:
            raise MaximumBalanceException(SOLDE_MAXIMUM)
        compte.solde += montant
        self.repository.save(compte)

    def debit(self, compte: Compte, montant: Decimal) -> None:
        if montant > compte.solde:
            raise InsufficientBalanceException(compte.solde)
        compte.solde -= montant
        self.repository.save(compte)

    def _get_owner_ids(self, user: User) -> Collection[int] | None:
        match user.role.nom:
            case NomRole.ADMIN:
                return None
            case NomRole.GESTIONNAIRE:
                return self.affectation_service.get_client_ids(user)
            case _:
                return [user.id]

    def _get_accessible(self, user: User, compte_id: int) -> Compte:
        compte = self.repository.get_by_id(compte_id)
        owner_ids = self._get_owner_ids(user)
        if compte is None or (owner_ids is not None and compte.id_user not in owner_ids):
            raise CompteNotFoundException()
        return compte

    def _generate_numero(self) -> str:
        while True:
            numero = "".join(secrets.choice("0123456789") for _ in range(LONGUEUR_NUMERO))
            if not self.repository.numero_exists(numero):
                return numero
