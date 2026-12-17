from app.modules.affectations.models import Affectation
from app.modules.affectations.schemas import AffectationResponse


def to_affectation_response(affectation: Affectation) -> AffectationResponse:
    return AffectationResponse(
        id=affectation.id,
        id_client=affectation.id_client,
        id_gestionnaire=affectation.id_gestionnaire,
        date_affectation=affectation.date_affectation,
    )
