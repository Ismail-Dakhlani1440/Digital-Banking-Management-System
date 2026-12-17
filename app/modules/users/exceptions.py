from app.core.exceptions import (
    AccessDeniedException,
    BusinessRuleException,
    ConflictException,
    NotAuthenticatedException,
    NotFoundException,
)


class UnknownCurrentUserException(NotAuthenticatedException):
    def __init__(self) -> None:
        super().__init__("L'en-tête X-User-Id est absent ou ne correspond à aucun utilisateur.")


class UserBlockedException(AccessDeniedException):
    code = "USER_BLOCKED"

    def __init__(self) -> None:
        super().__init__("Votre compte utilisateur est bloqué.")


class RoleNotAllowedException(AccessDeniedException):
    code = "ROLE_NOT_ALLOWED"

    def __init__(self) -> None:
        super().__init__("Votre rôle ne permet pas d'effectuer cette action.")


class EmailAlreadyUsedException(ConflictException):
    code = "EMAIL_ALREADY_USED"

    def __init__(self) -> None:
        super().__init__("Cet email est déjà utilisé.")


class UserNotFoundException(NotFoundException):
    code = "USER_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Cet utilisateur n'existe pas.")


class SelfBlockException(BusinessRuleException):
    code = "SELF_BLOCK_FORBIDDEN"

    def __init__(self) -> None:
        super().__init__("Vous ne pouvez pas bloquer votre propre compte utilisateur.")
