from fastapi import FastAPI

from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import setup_logging
from app.modules.affectations.router import clients_router
from app.modules.affectations.router import router as affectations_router
from app.modules.comptes.router import router as comptes_router
from app.modules.roles.router import router as roles_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router

setup_logging()

app = FastAPI(
    title="Digital Banking Management System",
    description="API for managing clients, accounts and transactions at FinBank Solutions.",
    version="0.1.0",
)

register_exception_handlers(app)
app.include_router(roles_router)
app.include_router(users_router)
app.include_router(affectations_router)
app.include_router(clients_router)
app.include_router(comptes_router)
app.include_router(transactions_router)


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
