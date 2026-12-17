from abc import ABC, abstractmethod

from app.modules.roles.models import NomRole, Role
from app.modules.roles.schemas import RoleResponse


class RoleService(ABC):
    @abstractmethod
    def list_roles(self) -> list[RoleResponse]: ...

    @abstractmethod
    def get_role(self, nom: NomRole) -> Role: ...
