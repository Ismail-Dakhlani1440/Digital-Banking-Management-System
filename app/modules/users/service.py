from abc import ABC, abstractmethod

from app.core.pagination import Page, PageParams
from app.modules.roles.models import NomRole
from app.modules.users.models import StatutUser, User
from app.modules.users.schemas import UserCreate, UserResponse, UserUpdate


class UserService(ABC):
    @abstractmethod
    def get_current_user(self, user_id: int) -> User: ...

    @abstractmethod
    def get_user(self, user_id: int) -> User: ...

    @abstractmethod
    def list_users(
        self,
        params: PageParams,
        search: str | None,
        role: NomRole | None,
        statut: StatutUser | None,
    ) -> Page[UserResponse]: ...

    @abstractmethod
    def create_user(self, data: UserCreate) -> UserResponse: ...

    @abstractmethod
    def update_user(self, user_id: int, data: UserUpdate) -> UserResponse: ...

    @abstractmethod
    def change_statut(self, user_id: int, statut: StatutUser, admin: User) -> UserResponse: ...
