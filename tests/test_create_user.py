from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.main import app
from app.modules.users.dependencies import get_user_repository
from app.modules.users.models import NomRole, Role, StatutUser, User

ADMIN = {"X-User-Id": "1"}
BODY = {"nom": "Alami", "prenom": "Sara", "email": "sara@finbank.ma", "role": "CLIENT"}


class FakeUserRepository:
    def __init__(self) -> None:
        self.users: dict[int, User] = {}
        self.add_error: Exception | None = None
        for role in (NomRole.ADMIN, NomRole.GESTIONNAIRE, NomRole.CLIENT):
            self.add(
                User(
                    nom="Test",
                    prenom="Test",
                    email=f"{role.lower()}@finbank.ma",
                    statut=StatutUser.ACTIF,
                    role=Role(nom=role),
                )
            )

    def get_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)

    def email_exists(self, email: str) -> bool:
        return any(user.email == email for user in self.users.values())

    def get_role(self, nom: NomRole) -> Role:
        return Role(nom=nom)

    def add(self, user: User) -> None:
        if self.add_error:
            raise self.add_error
        user.id = len(self.users) + 1
        self.users[user.id] = user


@pytest.fixture
def repository() -> FakeUserRepository:
    return FakeUserRepository()


@pytest.fixture
def session() -> Mock:
    return Mock()


@pytest.fixture
def client(repository: FakeUserRepository, session: Mock):
    app.dependency_overrides[get_user_repository] = lambda: repository
    app.dependency_overrides[get_db] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize("role", ["CLIENT", "GESTIONNAIRE"])
def test_admin_creates_a_user(client: TestClient, session: Mock, role: str) -> None:
    response = client.post("/users", json={**BODY, "role": role}, headers=ADMIN)

    assert response.status_code == 201
    assert response.json() == {**BODY, "id": 4, "role": role, "statut": "ACTIF"}
    session.commit.assert_called_once()


def test_email_is_saved_in_lowercase_and_names_are_trimmed(client: TestClient) -> None:
    body = {**BODY, "nom": "  Alami ", "email": "Sara@FinBank.MA"}
    response = client.post("/users", json=body, headers=ADMIN)

    assert response.json()["nom"] == "Alami"
    assert response.json()["email"] == "sara@finbank.ma"


def test_email_must_be_unique(client: TestClient, session: Mock) -> None:
    response = client.post(
        "/users", json={**BODY, "email": "CLIENT@finbank.ma"}, headers=ADMIN
    )

    assert response.status_code == 409
    assert response.json()["code"] == "EMAIL_ALREADY_USED"
    session.commit.assert_not_called()


def test_email_taken_at_the_same_moment_is_a_conflict(
    client: TestClient, repository: FakeUserRepository, session: Mock
) -> None:
    repository.add_error = IntegrityError("", {}, Exception("uq_users_email"))
    response = client.post("/users", json=BODY, headers=ADMIN)

    assert response.status_code == 409
    session.rollback.assert_called_once()


@pytest.mark.parametrize(
    ("field", "value"),
    [("nom", "   "), ("prenom", "x" * 101), ("email", "pas-un-email"), ("role", "ADMIN")],
)
def test_invalid_data_is_refused(client: TestClient, field: str, value: str) -> None:
    response = client.post("/users", json={**BODY, field: value}, headers=ADMIN)

    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == f"body.{field}"


@pytest.mark.parametrize(
    ("headers", "status"),
    [({}, 401), ({"X-User-Id": "2"}, 403), ({"X-User-Id": "3"}, 403)],
)
def test_only_an_admin_can_create_users(
    client: TestClient, headers: dict[str, str], status: int
) -> None:
    assert client.post("/users", json=BODY, headers=headers).status_code == status


@pytest.mark.parametrize(
    ("user_id", "role"), [("1", "ADMIN"), ("2", "GESTIONNAIRE"), ("3", "CLIENT")]
)
def test_me_returns_the_current_user(client: TestClient, user_id: str, role: str) -> None:
    response = client.get("/users/me", headers={"X-User-Id": user_id})

    assert response.status_code == 200
    assert response.json()["id"] == int(user_id)
    assert response.json()["role"] == role


def test_me_needs_a_user(client: TestClient) -> None:
    assert client.get("/users/me").status_code == 401
