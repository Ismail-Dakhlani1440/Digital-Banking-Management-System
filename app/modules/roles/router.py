from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.schemas import error_responses
from app.modules.roles.dependencies import get_role_service
from app.modules.roles.models import NomRole
from app.modules.roles.schemas import RoleResponse
from app.modules.roles.service import RoleService
from app.modules.users.dependencies import require_roles
from app.modules.users.models import User

router = APIRouter(prefix="/roles", tags=["Roles"])

Service = Annotated[RoleService, Depends(get_role_service)]
Admin = Annotated[User, Depends(require_roles(NomRole.ADMIN))]


@router.get("", summary="Lister les rôles", responses=error_responses())
def list_roles(admin: Admin, service: Service) -> list[RoleResponse]:
    return service.list_roles()
