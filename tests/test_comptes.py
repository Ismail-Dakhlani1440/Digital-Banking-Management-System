from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.modules.comptes.repository import CompteRepository
from tests.helpers import ADMIN, LINA, OMAR, SARA, YOUSSEF, as_user, assign, ids, open_compte


@pytest.fixture
def bank(api: TestClient) -> TestClient:
    assign(api, 4, 2)
    assign(api, 5, 3)
    return api


def test_open_both_types(bank: TestClient) -> None:
    courant = open_compte(bank, 4, "COURANT", OMAR)
    epargne = open_compte(bank, 4, "EPARGNE", OMAR)

    assert courant.status_code == epargne.status_code == 201
    body = courant.json()
    assert (body["solde"], body["statut"], body["id_client"]) == ("0.00", "ACTIF", 4)
    assert len(body["numero_compte"]) == 16 and body["numero_compte"].isdigit()
    assert body["numero_compte"] != epargne.json()["numero_compte"]


def test_one_account_of_each_type(bank: TestClient) -> None:
    open_compte(bank, 4, "COURANT", OMAR)
    response = open_compte(bank, 4, "COURANT", OMAR)

    assert (response.status_code, response.json()["code"]) == (409, "COMPTE_ALREADY_EXISTS")


def test_database_refuses_a_second_account_of_the_same_type(bank: TestClient) -> None:
    open_compte(bank, 4, "COURANT", OMAR)
    quiet = TestClient(bank.app, raise_server_exceptions=False)
    with patch.object(CompteRepository, "type_exists", return_value=False):
        assert open_compte(quiet, 4, "COURANT", OMAR).status_code >= 400

    assert len(ids(bank.get("/comptes", headers=SARA))) == 1


def test_a_gestionnaire_opens_accounts_only_for_their_clients(bank: TestClient) -> None:
    response = open_compte(bank, 5, "COURANT", OMAR)
    assert (response.status_code, response.json()["code"]) == (403, "CLIENT_NOT_ASSIGNED")

    for headers in (ADMIN, SARA):
        assert open_compte(bank, 4, "COURANT", headers).status_code == 403


def test_each_role_sees_only_its_accounts(bank: TestClient) -> None:
    sara = open_compte(bank, 4, "COURANT", OMAR).json()["id"]
    youssef = open_compte(bank, 5, "COURANT", LINA).json()["id"]

    expected = {1: [sara, youssef], 2: [sara], 3: [youssef], 4: [sara], 5: [youssef]}
    for user_id, visible in expected.items():
        headers = as_user(user_id)
        assert ids(bank.get("/comptes", headers=headers)) == visible
        for compte_id in (sara, youssef):
            status = 200 if compte_id in visible else 404
            assert bank.get(f"/comptes/{compte_id}", headers=headers).status_code == status

    assert ids(bank.get("/comptes?id_client=5", headers=SARA)) == []


def test_search_filter_and_sort(bank: TestClient) -> None:
    courant = open_compte(bank, 4, "COURANT", OMAR).json()
    epargne = open_compte(bank, 4, "EPARGNE", OMAR).json()
    other = open_compte(bank, 5, "COURANT", LINA).json()
    bank.patch(f"/comptes/{epargne['id']}/statut", json={"statut": "BLOQUE"}, headers=OMAR)

    def found(query: str) -> list[int]:
        return ids(bank.get(f"/comptes?{query}", headers=ADMIN))

    assert found("type_compte=COURANT") == [courant["id"], other["id"]]
    assert found("statut=BLOQUE") == [epargne["id"]]
    assert found("id_client=5") == [other["id"]]
    assert found("search=berrada") == [other["id"]]
    assert found(f"search={courant['numero_compte']}") == [courant["id"]]
    assert found("sort=id&order=desc&size=2") == [other["id"], epargne["id"]]


def test_block_and_unblock(bank: TestClient) -> None:
    compte_id = open_compte(bank, 4, "COURANT", OMAR).json()["id"]
    path = f"/comptes/{compte_id}/statut"

    assert bank.patch(path, json={"statut": "BLOQUE"}, headers=LINA).status_code == 404
    assert bank.patch(path, json={"statut": "BLOQUE"}, headers=SARA).status_code == 403
    assert bank.patch(path, json={"statut": "BLOQUE"}, headers=OMAR).json()["statut"] == "BLOQUE"
    assert bank.get(f"/comptes/{compte_id}", headers=SARA).json()["statut"] == "BLOQUE"
    assert bank.patch(path, json={"statut": "ACTIF"}, headers=OMAR).json()["statut"] == "ACTIF"


def test_owner_type_and_balance_cannot_be_changed(bank: TestClient) -> None:
    compte_id = open_compte(bank, 4, "COURANT", OMAR).json()["id"]
    before = bank.get(f"/comptes/{compte_id}", headers=SARA).json()
    body = {"statut": "ACTIF", "id_client": 5, "type_compte": "EPARGNE", "solde": "999"}
    path = f"/comptes/{compte_id}/statut"

    assert bank.patch(path, json=body, headers=OMAR).json() == before
    assert bank.get("/comptes", headers=YOUSSEF).json()["total"] == 0


def test_reassigned_client_changes_who_sees_the_account(bank: TestClient) -> None:
    compte_id = open_compte(bank, 4, "COURANT", OMAR).json()["id"]
    assign(bank, 4, 3)

    assert bank.get(f"/comptes/{compte_id}", headers=OMAR).status_code == 404
    assert bank.get(f"/comptes/{compte_id}", headers=LINA).status_code == 200
