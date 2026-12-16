from abc import ABC, abstractmethod

from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserResponse


class UserService(ABC):
    @abstractmethod
    def get_current_user(self, user_id: int) -> User: ...

    @abstractmethod
    def create_user(self, data: UserCreate) -> UserResponse: ...
