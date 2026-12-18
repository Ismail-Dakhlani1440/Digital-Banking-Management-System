from dataclasses import dataclass
from decimal import Decimal

from app.modules.comptes.models import TypeCompte


@dataclass(frozen=True)
class Limite:
    par_operation: Decimal
    par_jour: Decimal


LIMITES = {
    TypeCompte.COURANT: Limite(par_operation=Decimal("2000"), par_jour=Decimal("5000")),
    TypeCompte.EPARGNE: Limite(par_operation=Decimal("500"), par_jour=Decimal("1000")),
}
