import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exception_handlers import register_exception_handlers
from app.core.exceptions import (
    AccessDeniedException,
    BusinessRuleException,
    ConflictException,
    DBMSException,
    InvalidRequestException,
    NotAuthenticatedException,
    NotFoundException,
)


class CompteIntrouvableException(NotFoundException):
    code = "COMPTE_NOT_FOUND"


def build_client(exc: Exception | None = None) -> TestClient:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/test")
    def route(montant: int = 1) -> dict[str, int]:
        if exc:
            raise exc
        return {"montant": montant}

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("exc", "status", "code"),
    [
        (DBMSException("x"), 400, "DBMS_ERROR"),
        (InvalidRequestException("x"), 400, "INVALID_REQUEST"),
        (NotAuthenticatedException("x"), 401, "NOT_AUTHENTICATED"),
        (AccessDeniedException("x"), 403, "ACCESS_DENIED"),
        (NotFoundException("x"), 404, "NOT_FOUND"),
        (ConflictException("x"), 409, "CONFLICT"),
        (BusinessRuleException("x"), 422, "BUSINESS_RULE_VIOLATION"),
        (CompteIntrouvableException("x"), 404, "COMPTE_NOT_FOUND"),
    ],
)
def test_dbms_exceptions_become_http_errors(exc: DBMSException, status: int, code: str) -> None:
    response = build_client(exc).get("/test")

    assert response.status_code == status
    assert response.json() == {"code": code, "message": "x", "details": []}


def test_validation_error_names_the_field() -> None:
    response = build_client().get("/test", params={"montant": "abc"})

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert response.json()["details"][0]["field"] == "query.montant"


def test_unknown_route_uses_the_same_format() -> None:
    response = build_client().get("/inconnue")

    assert response.status_code == 404
    assert response.json() == {"code": "NOT_FOUND", "message": "Not Found", "details": []}


def test_unexpected_error_is_logged_but_not_exposed(caplog: pytest.LogCaptureFixture) -> None:
    response = build_client(RuntimeError("mot de passe secret")).get("/test")

    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert "secret" not in response.text
    assert "mot de passe secret" in caplog.text
