from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.comptes.dependencies import get_compte_service
from app.modules.comptes.service import CompteService
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.service import TransactionService
from app.modules.transactions.service_impl import TransactionServiceImpl


def get_transaction_repository(
    session: Annotated[Session, Depends(get_db)],
) -> TransactionRepository:
    return TransactionRepository(session)


def get_transaction_service(
    session: Annotated[Session, Depends(get_db)],
    repository: Annotated[TransactionRepository, Depends(get_transaction_repository)],
    compte_service: Annotated[CompteService, Depends(get_compte_service)],
) -> TransactionService:
    return TransactionServiceImpl(session, repository, compte_service)
