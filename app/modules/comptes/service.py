from abc import ABC, abstractmethod

from app.core.pagination import Page, PageParams
from app.modules.comptes.models import StatutCompte, TypeCompte
from app.modules.comptes.schemas import CompteCreate, CompteResponse
from app.modules.users.models import User


class CompteService(ABC):
    @abstractmethod
    def open_compte(self, gestionnaire: User, data: CompteCreate) -> CompteResponse: ...

    @abstractmethod
    def change_statut(
        self, gestionnaire: User, compte_id: int, statut: StatutCompte
    ) -> CompteResponse: ...

    @abstractmethod
    def get_compte(self, user: User, compte_id: int) -> CompteResponse: ...

    @abstractmethod
    def list_comptes(
        self,
        user: User,
        params: PageParams,
        search: str | None,
        type_compte: TypeCompte | None,
        statut: StatutCompte | None,
        client_id: int | None,
    ) -> Page[CompteResponse]: ...
