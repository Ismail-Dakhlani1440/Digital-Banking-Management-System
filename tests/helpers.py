from fastapi.testclient import TestClient


def as_user(user_id: int) -> dict[str, str]:
    return {"X-User-Id": str(user_id)}


ADMIN = as_user(1)
OMAR = as_user(2)
LINA = as_user(3)
SARA = as_user(4)
YOUSSEF = as_user(5)


def assign(api: TestClient, client_id: int, gestionnaire_id: int):
    return api.put(
        f"/clients/{client_id}/gestionnaire",
        json={"id_gestionnaire": gestionnaire_id},
        headers=ADMIN,
    )


def open_compte(api: TestClient, client_id: int, type_compte: str, headers: dict[str, str]):
    body = {"id_client": client_id, "type_compte": type_compte}
    return api.post("/comptes", json=body, headers=headers)


def ids(response) -> list[int]:
    assert response.status_code == 200, response.text
    return [item["id"] for item in response.json()["items"]]
