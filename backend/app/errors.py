class DomainError(Exception):
    status_code = 400
    code = "ERROR"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class Unauthenticated(DomainError):
    status_code = 401
    code = "UNAUTHENTICATED"


class Forbidden(DomainError):
    status_code = 403
    code = "FORBIDDEN"


class NotFound(DomainError):
    status_code = 404
    code = "NOT_FOUND"


class InvalidState(DomainError):
    status_code = 409
    code = "INVALID_STATE"


class ValidationFailed(DomainError):
    status_code = 422
    code = "VALIDATION_ERROR"


class FutureDate(DomainError):
    status_code = 422
    code = "FUTURE_DATE"


class OverClaimLimit(DomainError):
    status_code = 422
    code = "OVER_CLAIM_LIMIT"


class ExpenseTooOld(DomainError):
    status_code = 422
    code = "EXPENSE_TOO_OLD"


class MonthlyLimitExceeded(DomainError):
    status_code = 422
    code = "MONTHLY_LIMIT_EXCEEDED"


class DuplicateClaim(DomainError):
    status_code = 409
    code = "DUPLICATE_CLAIM"


class CommentRequired(DomainError):
    status_code = 422
    code = "COMMENT_REQUIRED"
