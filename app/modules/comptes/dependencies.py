from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.affectations.dependencies import get_affectation_service
from app.modules.affectations.service import AffectationService
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.service import CompteService
from app.modules.comptes.service_impl import CompteServiceImpl


def get_compte_repository(session: Annotated[Session, Depends(get_db)]) -> CompteRepository:
    return CompteRepository(session)


def get_compte_service(
    session: Annotated[Session, Depends(get_db)],
    repository: Annotated[CompteRepository, Depends(get_compte_repository)],
    affectation_service: Annotated[AffectationService, Depends(get_affectation_service)],
) -> CompteService:
    return CompteServiceImpl(session, repository, affectation_service)
