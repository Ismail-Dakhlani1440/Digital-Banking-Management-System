from decimal import Decimal

from app.core.exceptions import BusinessRuleException


class SameCompteException(BusinessRuleException):
    code = "SAME_COMPTE"

    def __init__(self) -> None:
        super().__init__("Le compte source et le compte destination doivent être différents.")


class OperationLimitExceededException(BusinessRuleException):
    code = "OPERATION_LIMIT_EXCEEDED"

    def __init__(self, limite: Decimal) -> None:
        super().__init__(f"Un retrait sur ce compte ne peut pas dépasser {limite} MAD.")


class DailyLimitExceededException(BusinessRuleException):
    code = "DAILY_LIMIT_EXCEEDED"

    def __init__(self, limite: Decimal, restant: Decimal) -> None:
        super().__init__(
            f"La limite de retrait de {limite} MAD par jour est dépassée. "
            f"Montant encore disponible aujourd'hui : {restant} MAD."
        )
