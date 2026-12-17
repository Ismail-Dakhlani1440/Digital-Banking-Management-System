from app.core.exceptions import NotFoundException


class RoleNotFoundException(NotFoundException):
    code = "ROLE_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Ce rôle n'existe pas.")
