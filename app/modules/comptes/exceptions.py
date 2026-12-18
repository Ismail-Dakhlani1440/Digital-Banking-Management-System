from decimal import Decimal

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException


class CompteNotFoundException(NotFoundException):
    code = "COMPTE_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__("Ce compte n'existe pas ou ne vous est pas accessible.")


class CompteAlreadyExistsException(ConflictException):
    code = "COMPTE_ALREADY_EXISTS"

    def __init__(self) -> None:
        super().__init__("Ce client possède déjà un compte de ce type.")


class CompteBlockedException(BusinessRuleException):
    code = "COMPTE_BLOCKED"

    def __init__(self, numero_compte: str) -> None:
        super().__init__(f"Le compte {numero_compte} est bloqué : aucune opération n'est possible.")


class InsufficientBalanceException(BusinessRuleException):
    code = "INSUFFICIENT_BALANCE"

    def __init__(self, solde: Decimal) -> None:
        super().__init__(f"Solde insuffisant : ce compte contient {solde} MAD.")


class MaximumBalanceException(BusinessRuleException):
    code = "MAXIMUM_BALANCE_EXCEEDED"

    def __init__(self, maximum: Decimal) -> None:
        super().__init__(f"Le solde d'un compte ne peut pas dépasser {maximum} MAD.")
