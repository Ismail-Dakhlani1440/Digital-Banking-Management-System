from http import HTTPStatus
from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []


ERROR_DESCRIPTIONS = {
    HTTPStatus.BAD_REQUEST: "Requête invalide",
    HTTPStatus.UNAUTHORIZED: "Utilisateur inconnu",
    HTTPStatus.FORBIDDEN: "Accès refusé",
    HTTPStatus.NOT_FOUND: "Ressource introuvable",
    HTTPStatus.CONFLICT: "Conflit avec une donnée existante",
    HTTPStatus.UNPROCESSABLE_ENTITY: "Données invalides ou règle métier non respectée",
}


def error_responses(*statuses: HTTPStatus) -> dict[int | str, dict[str, Any]]:
    return {
        status: {"model": ErrorResponse, "description": ERROR_DESCRIPTIONS[status]}
        for status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN, *statuses)
    }
