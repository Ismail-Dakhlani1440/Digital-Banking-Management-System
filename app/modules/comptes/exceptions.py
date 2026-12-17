from app.core.exceptions import ConflictException, NotFoundException


class CompteNotFoundException(NotFoundException):
    code = "COMPTE_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Ce compte n'existe pas ou ne vous est pas accessible.")


class CompteAlreadyExistsException(ConflictException):
    code = "COMPTE_ALREADY_EXISTS"

    def __init__(self) -> None:
        super().__init__("Ce client possède déjà un compte de ce type.")
