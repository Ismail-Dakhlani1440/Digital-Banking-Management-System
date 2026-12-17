from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.modules.roles.models import NomRole, Role
from app.modules.users.models import StatutUser, User

USERS = [
    ("Admin", "FinBank", NomRole.ADMIN, StatutUser.ACTIF),
    ("Idrissi", "Omar", NomRole.GESTIONNAIRE, StatutUser.ACTIF),
    ("Tazi", "Lina", NomRole.GESTIONNAIRE, StatutUser.ACTIF),
    ("Alami", "Sara", NomRole.CLIENT, StatutUser.ACTIF),
    ("Berrada", "Youssef", NomRole.CLIENT, StatutUser.ACTIF),
    ("Chraibi", "Nadia", NomRole.GESTIONNAIRE, StatutUser.BLOQUE),
]


@pytest.fixture
def api() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        roles = {nom: Role(nom=nom) for nom in NomRole}
        for nom, prenom, role, statut in USERS:
            email = f"{prenom.lower()}@finbank.ma"
            session.add(
                User(nom=nom, prenom=prenom, email=email, statut=statut, role=roles[role])
            )
            session.flush()
        session.commit()

    def get_test_db() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
