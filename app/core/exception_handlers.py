import logging
from collections.abc import Mapping
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    AccessDeniedException,
    BusinessRuleException,
    ConflictException,
    DBMSException,
    InvalidRequestException,
    NotAuthenticatedException,
    NotFoundException,
)
from app.core.schemas import ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)

STATUS_BY_EXCEPTION: dict[type[DBMSException], HTTPStatus] = {
    InvalidRequestException: HTTPStatus.BAD_REQUEST,
    NotAuthenticatedException: HTTPStatus.UNAUTHORIZED,
    AccessDeniedException: HTTPStatus.FORBIDDEN,
    NotFoundException: HTTPStatus.NOT_FOUND,
    ConflictException: HTTPStatus.CONFLICT,
    BusinessRuleException: HTTPStatus.UNPROCESSABLE_ENTITY,
}


def get_status(exc: DBMSException) -> HTTPStatus:
    for exception_class in type(exc).__mro__:
        if exception_class in STATUS_BY_EXCEPTION:
            return STATUS_BY_EXCEPTION[exception_class]
    return HTTPStatus.BAD_REQUEST


def error_response(
    status: int,
    code: str,
    message: str,
    details: list[ErrorDetail] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(code=code, message=message, details=details or [])
    return JSONResponse(status_code=status, content=body.model_dump(), headers=headers)


def handle_dbms_exception(request: Request, exc: DBMSException) -> JSONResponse:
    status = get_status(exc)
    logger.warning("%s %s -> %d %s", request.method, request.url.path, status, exc.code)
    return error_response(status, exc.code, exc.message)


def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        ErrorDetail(field=".".join(str(part) for part in error["loc"]), message=error["msg"])
        for error in exc.errors()
    ]
    return error_response(
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "VALIDATION_ERROR",
        "Les données envoyées sont invalides.",
        details,
    )


def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    code = HTTPStatus(exc.status_code).name
    return error_response(exc.status_code, code, str(exc.detail), headers=exc.headers)


def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Erreur inattendue sur %s %s", request.method, request.url.path, exc_info=exc)
    return error_response(
        HTTPStatus.INTERNAL_SERVER_ERROR,
        "INTERNAL_ERROR",
        "Une erreur interne est survenue.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DBMSException, handle_dbms_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.add_exception_handler(Exception, handle_unexpected_error)
