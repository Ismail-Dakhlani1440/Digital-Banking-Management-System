from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.affectations.repository import AffectationRepository
from app.modules.affectations.service import AffectationService
from app.modules.affectations.service_impl import AffectationServiceImpl
from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


def get_affectation_repository(
    session: Annotated[Session, Depends(get_db)],
) -> AffectationRepository:
    return AffectationRepository(session)


def get_affectation_service(
    session: Annotated[Session, Depends(get_db)],
    repository: Annotated[AffectationRepository, Depends(get_affectation_repository)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> AffectationService:
    return AffectationServiceImpl(session, repository, user_service)


