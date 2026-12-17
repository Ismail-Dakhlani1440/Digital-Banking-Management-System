import pytest
from fastapi.testclient import TestClient

from tests.helpers import ADMIN, OMAR, SARA, ids


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("", [1, 2, 3, 4, 5, 6]),
        ("search=ALAMI", [4]),
        ("search=sara alami", [4]),
        ("search=sara berrada", []),
        ("search=lina@finbank", [3]),
        ("search=%25", []),
        ("role=CLIENT", [4, 5]),
        ("statut=BLOQUE", [6]),
        ("role=GESTIONNAIRE&statut=ACTIF", [2, 3]),
        ("sort=nom&order=desc", [3, 2, 6, 5, 4, 1]),
        ("page=2&size=4", [5, 6]),
    ],
)
def test_list_search_filter_sort(api: TestClient, query: str, expected: list[int]) -> None:
    assert ids(api.get(f"/users?{query}", headers=ADMIN)) == expected


def test_page_information(api: TestClient) -> None:
    body = api.get("/users?size=4", headers=ADMIN).json()

    assert (body["total"], body["page"], body["size"], body["pages"]) == (6, 1, 4, 2)


def test_invalid_filters(api: TestClient) -> None:
    assert api.get("/users?sort=mot_de_passe", headers=ADMIN).status_code == 400
    assert api.get("/users?role=PATRON", headers=ADMIN).status_code == 422


def test_roles(api: TestClient) -> None:
    roles = api.get("/roles", headers=ADMIN).json()

    assert {role["nom"] for role in roles} == {"CLIENT", "GESTIONNAIRE", "ADMIN"}


@pytest.mark.parametrize("path", ["/users", "/roles"])
def test_only_an_admin_can_list(api: TestClient, path: str) -> None:
    assert api.get(path).status_code == 401
    assert api.get(path, headers=OMAR).status_code == 403
    assert api.get(path, headers=SARA).status_code == 403
