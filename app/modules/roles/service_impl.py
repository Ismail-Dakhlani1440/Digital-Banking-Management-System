from app.modules.roles.exceptions import RoleNotFoundException
from app.modules.roles.mapper import to_role_response
from app.modules.roles.models import NomRole, Role
from app.modules.roles.repository import RoleRepository
from app.modules.roles.schemas import RoleResponse
from app.modules.roles.service import RoleService


class RoleServiceImpl(RoleService):
    def __init__(self, repository: RoleRepository) -> None:
        self.repository = repository

    def list_roles(self) -> list[RoleResponse]:
        return [to_role_response(role) for role in self.repository.get_all()]

    def get_role(self, nom: NomRole) -> Role:
        role = self.repository.get_by_nom(nom)
        if role is None:
            raise RoleNotFoundException()
        return role
