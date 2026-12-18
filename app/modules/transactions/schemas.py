from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import Query
from pydantic import BaseModel, Field, StringConstraints

from app.core.params import MAX_ID, IdFilter
from app.modules.transactions.models import TypeTransaction

IdCompte = Annotated[int, Field(ge=1, le=MAX_ID)]
Montant = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
Motif = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
MontantFilter = Annotated[Decimal | None, Query(ge=0, max_digits=12, decimal_places=2)]


class OperationCreate(BaseModel):
    id_compte: IdCompte
    montant: Montant
    motif: Motif | None = None


class VirementCreate(BaseModel):
    id_compte_source: IdCompte
    id_compte_destination: IdCompte
    montant: Montant
    motif: Motif | None = None


class TransactionResponse(BaseModel):
    id: int
    type: TypeTransaction
    montant: Decimal
    date: datetime
    motif: str | None
    id_compte_source: int | None
    id_compte_destination: int | None


@dataclass(frozen=True)
class TransactionFilters:
    type: TypeTransaction | None = None
    id_compte: IdFilter = None
    date_debut: date | None = None
    date_fin: date | None = None
    montant_min: MontantFilter = None
    montant_max: MontantFilter = None
