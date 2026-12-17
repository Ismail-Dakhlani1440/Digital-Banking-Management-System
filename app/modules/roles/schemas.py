from pydantic import BaseModel

from app.modules.roles.models import NomRole


class RoleResponse(BaseModel):
    id: int
    nom: NomRole
