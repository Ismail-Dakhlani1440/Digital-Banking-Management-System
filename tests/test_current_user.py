import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.exception_handlers import register_exception_handlers
from app.modules.roles.models import NomRole, Role
from app.modules.users.dependencies import CurrentUser, get_user_repository, require_roles
from app.modules.users.models import StatutUser, User


def build_user(user_id: int, role: NomRole, statut: StatutUser = StatutUser.ACTIF) -> User:
    return User(id=user_id, statut=statut, role=Role(nom=role))


class FakeUserRepository:
    users = {
        1: build_user(1, NomRole.ADMIN),
        2: build_user(2, NomRole.GESTIONNAIRE),
        3: build_user(3, NomRole.CLIENT),
        4: build_user(4, NomRole.ADMIN, StatutUser.BLOQUE),
    }

    def get_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    register_exception_handlers(app)
    app.dependency_overrides[get_user_repository] = FakeUserRepository

    @app.get("/me")
    def me(user: CurrentUser) -> int:
        return user.id

    @app.get("/admin", dependencies=[Depends(require_roles(NomRole.ADMIN))])
    def admin() -> str:
        return "ok"

    @app.get("/staff", dependencies=[Depends(require_roles(NomRole.ADMIN, NomRole.GESTIONNAIRE))])
    def staff() -> str:
        return "ok"

    return TestClient(app)


def test_header_identifies_the_user(client: TestClient) -> None:
    response = client.get("/me", headers={"X-User-Id": "3"})

    assert response.status_code == 200
    assert response.json() == 3


@pytest.mark.parametrize("value", [None, "", "abc", "0", "-1", "99", "99999999999"])
def test_missing_or_unknown_user_is_refused(client: TestClient, value: str | None) -> None:
    headers = {} if value is None else {"X-User-Id": value}
    response = client.get("/me", headers=headers)

    assert response.status_code == 401
    assert response.json()["code"] == "NOT_AUTHENTICATED"


@pytest.mark.parametrize("path", ["/me", "/admin"])
def test_blocked_user_can_do_nothing(client: TestClient, path: str) -> None:
    response = client.get(path, headers={"X-User-Id": "4"})

    assert response.status_code == 403
    assert response.json()["code"] == "USER_BLOCKED"


@pytest.mark.parametrize(
    ("path", "user_id", "status"),
    [
        ("/admin", 1, 200),
        ("/admin", 2, 403),
        ("/admin", 3, 403),
        ("/staff", 1, 200),
        ("/staff", 2, 200),
        ("/staff", 3, 403),
    ],
)
def test_only_allowed_roles_pass(
    client: TestClient, path: str, user_id: int, status: int
) -> None:
    response = client.get(path, headers={"X-User-Id": str(user_id)})

    assert response.status_code == status
    if status == 403:
        assert response.json()["code"] == "ROLE_NOT_ALLOWED"
