from abc import ABC, abstractmethod

from app.core.pagination import Page, PageParams
from app.modules.transactions.schemas import (
    OperationCreate,
    TransactionFilters,
    TransactionResponse,
    VirementCreate,
)
from app.modules.users.models import User


class TransactionService(ABC):
    @abstractmethod
    def deposit(self, client: User, data: OperationCreate) -> TransactionResponse: ...

    @abstractmethod
    def withdraw(self, client: User, data: OperationCreate) -> TransactionResponse: ...

    @abstractmethod
    def transfer(self, client: User, data: VirementCreate) -> TransactionResponse: ...

    @abstractmethod
    def list_transactions(
        self, user: User, params: PageParams, filters: TransactionFilters
    ) -> Page[TransactionResponse]: ...
