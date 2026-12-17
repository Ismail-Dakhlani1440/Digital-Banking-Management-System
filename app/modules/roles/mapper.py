from app.modules.roles.models import Role
from app.modules.roles.schemas import RoleResponse


def to_role_response(role: Role) -> RoleResponse:
    return RoleResponse(id=role.id, nom=role.nom)
