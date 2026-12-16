class DBMSException(Exception):
    code = "DBMS_ERROR"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidRequestException(DBMSException):
    code = "INVALID_REQUEST"


class NotAuthenticatedException(DBMSException):
    code = "NOT_AUTHENTICATED"


class AccessDeniedException(DBMSException):
    code = "ACCESS_DENIED"


class NotFoundException(DBMSException):
    code = "NOT_FOUND"


class ConflictException(DBMSException):
    code = "CONFLICT"


class BusinessRuleException(DBMSException):
    code = "BUSINESS_RULE_VIOLATION"
