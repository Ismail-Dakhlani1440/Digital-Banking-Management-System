from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.modules.affectations.repository import AffectationRepository
from tests.helpers import ADMIN, LINA, OMAR, SARA, assign, ids, open_compte


def test_assign_then_reassign_keeps_one_gestionnaire(api: TestClient) -> None:
    first = assign(api, 4, 2)
    assert first.status_code == 200
    assert ids(api.get("/clients", headers=OMAR)) == [4]

    second = assign(api, 4, 3)
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["id_gestionnaire"] == 3
    assert ids(api.get("/clients", headers=OMAR)) == []
    assert ids(api.get("/clients", headers=LINA)) == [4]


def test_same_assignment_keeps_its_date(api: TestClient) -> None:
    assign(api, 4, 2)
    before = api.get("/affectations", headers=ADMIN).json()["items"]
    assign(api, 4, 2)

    assert api.get("/affectations", headers=ADMIN).json()["items"] == before


@pytest.mark.parametrize(
    ("client_id", "gestionnaire_id", "status", "code"),
    [
        (2, 3, 422, "NOT_A_CLIENT"),
        (4, 5, 422, "NOT_A_GESTIONNAIRE"),
        (4, 1, 422, "NOT_A_GESTIONNAIRE"),
        (4, 6, 422, "GESTIONNAIRE_BLOCKED"),
        (99, 2, 404, "USER_NOT_FOUND"),
        (4, 99, 404, "USER_NOT_FOUND"),
    ],
)
def test_invalid_assignment(
    api: TestClient, client_id: int, gestionnaire_id: int, status: int, code: str
) -> None:
    response = assign(api, client_id, gestionnaire_id)

    assert response.status_code == status
    assert response.json()["code"] == code


def test_only_an_admin_assigns(api: TestClient) -> None:
    for headers in (OMAR, SARA):
        response = api.put(
            "/clients/4/gestionnaire", json={"id_gestionnaire": 2}, headers=headers
        )
        assert response.status_code == 403
        assert api.get("/affectations", headers=headers).status_code == 403


def test_affectations_filtered_by_gestionnaire(api: TestClient) -> None:
    assign(api, 4, 2)
    second = assign(api, 5, 3).json()

    assert len(ids(api.get("/affectations", headers=ADMIN))) == 2
    assert ids(api.get("/affectations?id_gestionnaire=3", headers=ADMIN)) == [second["id"]]


def test_search_my_clients_by_name_email_or_account_number(api: TestClient) -> None:
    assign(api, 4, 2)
    assign(api, 5, 2)
    numero = open_compte(api, 4, "COURANT", OMAR).json()["numero_compte"]

    assert ids(api.get("/clients", headers=OMAR)) == [4, 5]
    assert ids(api.get("/clients?search=berrada", headers=OMAR)) == [5]
    assert ids(api.get("/clients?search=sara@", headers=OMAR)) == [4]
    assert ids(api.get(f"/clients?search={numero}", headers=OMAR)) == [4]
    assert ids(api.get(f"/clients?search={numero}", headers=LINA)) == []


def test_update_my_client(api: TestClient) -> None:
    assign(api, 4, 2)
    body = {"nom": "Alaoui", "email": "S.Alaoui@finbank.ma"}
    response = api.patch("/clients/4", json=body, headers=OMAR)

    assert response.status_code == 200
    assert response.json()["nom"] == "Alaoui"
    assert response.json()["prenom"] == "Sara"
    assert response.json()["email"] == "s.alaoui@finbank.ma"


def test_update_refused(api: TestClient) -> None:
    assign(api, 4, 2)

    other = api.patch("/clients/4", json={"nom": "X"}, headers=LINA)
    assert (other.status_code, other.json()["code"]) == (403, "CLIENT_NOT_ASSIGNED")

    taken = api.patch("/clients/4", json={"email": "youssef@finbank.ma"}, headers=OMAR)
    assert (taken.status_code, taken.json()["code"]) == (409, "EMAIL_ALREADY_USED")

    same = api.patch("/clients/4", json={"email": "sara@finbank.ma"}, headers=OMAR)
    assert same.status_code == 200


def test_role_and_statut_cannot_be_changed_by_a_gestionnaire(api: TestClient) -> None:
    assign(api, 4, 2)
    body = {"role": "ADMIN", "statut": "BLOQUE"}
    response = api.patch("/clients/4", json=body, headers=OMAR)

    assert response.json()["role"] == "CLIENT"
    assert response.json()["statut"] == "ACTIF"


def test_database_refuses_a_second_gestionnaire(api: TestClient) -> None:
    assign(api, 4, 2)
    quiet = TestClient(api.app, raise_server_exceptions=False)
    with patch.object(AffectationRepository, "get_by_client", return_value=None):
        assert assign(quiet, 4, 3).status_code >= 400

    assert ids(api.get("/clients", headers=OMAR)) == [4]
