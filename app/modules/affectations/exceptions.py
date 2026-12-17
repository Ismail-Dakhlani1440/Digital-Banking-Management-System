from app.core.exceptions import AccessDeniedException, BusinessRuleException, ConflictException


class NotAClientException(BusinessRuleException):
    code = "NOT_A_CLIENT"

    def __init__(self) -> None:
        super().__init__("Cet utilisateur n'est pas un client.")


class NotAGestionnaireException(BusinessRuleException):
    code = "NOT_A_GESTIONNAIRE"

    def __init__(self) -> None:
        super().__init__("Cet utilisateur n'est pas un gestionnaire.")


class GestionnaireBlockedException(BusinessRuleException):
    code = "GESTIONNAIRE_BLOCKED"

    def __init__(self) -> None:
        super().__init__("Ce gestionnaire est bloqué et ne peut pas recevoir de client.")


class ClientNotAssignedException(AccessDeniedException):
    code = "CLIENT_NOT_ASSIGNED"

    def __init__(self) -> None:
        super().__init__("Ce client ne vous est pas affecté.")


class AffectationConflictException(ConflictException):
    code = "AFFECTATION_CONFLICT"

    def __init__(self) -> None:
        super().__init__("Ce client vient d'être affecté par une autre requête. Réessayez.")
