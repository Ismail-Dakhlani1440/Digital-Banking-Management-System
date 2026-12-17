from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.roles.repository import RoleRepository
from app.modules.roles.service import RoleService
from app.modules.roles.service_impl import RoleServiceImpl


def get_role_repository(session: Annotated[Session, Depends(get_db)]) -> RoleRepository:
    return RoleRepository(session)


def get_role_service(
    repository: Annotated[RoleRepository, Depends(get_role_repository)],
) -> RoleService:
    return RoleServiceImpl(repository)
