from decimal import Decimal

from app.modules.comptes.models import Compte, StatutCompte
from app.modules.comptes.schemas import CompteCreate, CompteResponse


def to_compte(data: CompteCreate, numero_compte: str) -> Compte:
    return Compte(
        numero_compte=numero_compte,
        solde=Decimal("0.00"),
        type_compte=data.type_compte,
        statut=StatutCompte.ACTIF,
        id_user=data.id_client,
    )


def to_compte_response(compte: Compte) -> CompteResponse:
    return CompteResponse(
        id=compte.id,
        numero_compte=compte.numero_compte,
        type_compte=compte.type_compte,
        statut=compte.statut,
        solde=compte.solde,
        date_ouverture=compte.date_ouverture,
        id_client=compte.id_user,
    )
