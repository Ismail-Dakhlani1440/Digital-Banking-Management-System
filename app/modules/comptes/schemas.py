from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

from app.core.params import MAX_ID
from app.modules.comptes.models import StatutCompte, TypeCompte


class CompteCreate(BaseModel):
    id_client: Annotated[int, Field(ge=1, le=MAX_ID)]
    type_compte: TypeCompte


class CompteStatutUpdate(BaseModel):
    statut: StatutCompte


class CompteResponse(BaseModel):
    id: int
    numero_compte: str
    type_compte: TypeCompte
    statut: StatutCompte
    solde: Decimal
    date_ouverture: datetime
    id_client: int
