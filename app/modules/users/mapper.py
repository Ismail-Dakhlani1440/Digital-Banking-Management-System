from app.modules.users.models import Role, StatutUser, User
from app.modules.users.schemas import RoleResponse, UserCreate, UserResponse


def to_user(data: UserCreate, role: Role) -> User:
    return User(
        nom=data.nom,
        prenom=data.prenom,
        email=data.email,
        statut=StatutUser.ACTIF,
        role=role,
    )


def to_user_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        nom=user.nom,
        prenom=user.prenom,
        email=user.email,
        statut=user.statut,
        role=user.role.nom,
    )


def to_role_response(role: Role) -> RoleResponse:
    return RoleResponse(id=role.id, nom=role.nom)
