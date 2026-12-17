from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints

from app.modules.users.models import NomRole, StatutUser

Nom = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Email = Annotated[EmailStr, Field(max_length=255), AfterValidator(str.lower)]


class UserCreate(BaseModel):
    nom: Nom
    prenom: Nom
    email: Email
    role: Literal[NomRole.CLIENT, NomRole.GESTIONNAIRE]


class UserUpdate(BaseModel):
    nom: Nom | None = None
    prenom: Nom | None = None
    email: Email | None = None


class UserStatutUpdate(BaseModel):
    statut: StatutUser


class UserResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    statut: StatutUser
    role: NomRole


class RoleResponse(BaseModel):
    id: int
    nom: NomRole
