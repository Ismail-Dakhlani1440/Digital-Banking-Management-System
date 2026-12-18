import logging
from datetime import datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.pagination import Page, PageParams
from app.modules.comptes.models import Compte
from app.modules.comptes.service import CompteService
from app.modules.transactions.exceptions import (
    DailyLimitExceededException,
    OperationLimitExceededException,
    SameCompteException,
)
from app.modules.transactions.limits import LIMITES
from app.modules.transactions.mapper import to_transaction_response
from app.modules.transactions.models import Depot, Retrait, Transaction, Virement
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    OperationCreate,
    TransactionFilters,
    TransactionResponse,
    VirementCreate,
)
from app.modules.transactions.service import TransactionService
from app.modules.users.models import User

logger = logging.getLogger(__name__)

FUSEAU = ZoneInfo("Africa/Casablanca")


class TransactionServiceImpl(TransactionService):
    def __init__(
        self,
        session: Session,
        repository: TransactionRepository,
        compte_service: CompteService,
    ) -> None:
        self.session = session
        self.repository = repository
        self.compte_service = compte_service

    def deposit(self, client: User, data: OperationCreate) -> TransactionResponse:
        compte = self.compte_service.lock_compte(client, data.id_compte)
        self.compte_service.credit(compte, data.montant)
        return self._save(Depot(id_compte=compte.id, montant=data.montant, motif=data.motif))

    def withdraw(self, client: User, data: OperationCreate) -> TransactionResponse:
        compte = self.compte_service.lock_compte(client, data.id_compte)
        self._check_limits(compte, data.montant)
        self.compte_service.debit(compte, data.montant)
        return self._save(Retrait(id_compte=compte.id, montant=data.montant, motif=data.motif))

    def transfer(self, client: User, data: VirementCreate) -> TransactionResponse:
        if data.id_compte_source == data.id_compte_destination:
            raise SameCompteException()
        comptes = {
            compte_id: self.compte_service.lock_compte(client, compte_id)
            for compte_id in sorted([data.id_compte_source, data.id_compte_destination])
        }
        self.compte_service.debit(comptes[data.id_compte_source], data.montant)
        self.compte_service.credit(comptes[data.id_compte_destination], data.montant)
        return self._save(
            Virement(
                id_compte_source=data.id_compte_source,
                id_compte_destination=data.id_compte_destination,
                montant=data.montant,
                motif=data.motif,
            )
        )

    def list_transactions(
        self, user: User, params: PageParams, filters: TransactionFilters
    ) -> Page[TransactionResponse]:
        debut = filters.date_debut and datetime.combine(filters.date_debut, time.min, FUSEAU)
        fin = filters.date_fin and datetime.combine(filters.date_fin, time.max, FUSEAU)
        transactions, total = self.repository.get_page(
            params,
            self.compte_service.get_accessible_ids(user),
            filters.type,
            filters.id_compte,
            debut,
            fin,
            filters.montant_min,
            filters.montant_max,
        )
        items = [to_transaction_response(transaction) for transaction in transactions]
        return Page.create(items, total, params)

    def _check_limits(self, compte: Compte, montant: Decimal) -> None:
        limite = LIMITES[compte.type_compte]
        if montant > limite.par_operation:
            raise OperationLimitExceededException(limite.par_operation)
        debut_du_jour = datetime.combine(datetime.now(FUSEAU), time.min, FUSEAU)
        restant = limite.par_jour - self.repository.get_total_retraits(compte.id, debut_du_jour)
        if montant > restant:
            raise DailyLimitExceededException(limite.par_jour, restant)

    def _save(self, transaction: Transaction) -> TransactionResponse:
        self.repository.save(transaction)
        response = to_transaction_response(transaction)
        self.session.commit()
        logger.info("%s %d de %s MAD effectué", response.type, response.id, response.montant)
        return response
