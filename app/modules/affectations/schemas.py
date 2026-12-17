from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field

from app.core.params import MAX_ID


class AffectationUpdate(BaseModel):
    id_gestionnaire: Annotated[int, Field(ge=1, le=MAX_ID)]


class AffectationResponse(BaseModel):
    id: int
    id_client: int
    id_gestionnaire: int
    date_affectation: datetime
