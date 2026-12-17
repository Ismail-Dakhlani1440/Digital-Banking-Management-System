from abc import ABC, abstractmethod
from collections.abc import Sequence

from app.core.pagination import Page, PageParams
from app.modules.affectations.schemas import AffectationResponse
from app.modules.users.models import User
from app.modules.users.schemas import UserResponse, UserUpdate


class AffectationService(ABC):
    @abstractmethod
    def assign(self, client_id: int, gestionnaire_id: int) -> AffectationResponse: ...

    @abstractmethod
    def list_affectations(
        self, params: PageParams, gestionnaire_id: int | None
    ) -> Page[AffectationResponse]: ...

    @abstractmethod
    def list_clients(
        self, gestionnaire: User, params: PageParams, search: str | None
    ) -> Page[UserResponse]: ...

    @abstractmethod
    def update_client(
        self, gestionnaire: User, client_id: int, data: UserUpdate
    ) -> UserResponse: ...

    @abstractmethod
    def get_client_ids(self, gestionnaire: User) -> Sequence[int]: ...

    @abstractmethod
    def check_assigned(self, gestionnaire: User, client_id: int) -> None: ...
