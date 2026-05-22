"""
custom_exceptions.py
--------------------
Custom exception classes for the AI Voice Interview Backend System.

Each exception stores:
  - message : human-readable description of what went wrong
  - detail  : optional extra context (e.g. the bad value, the session id, etc.)
"""


class SessionNotFoundError(Exception):
    """
    Raised when a requested interview session does not exist.

    HTTP status: 404 Not Found
    """

    def __init__(self, message: str = "Session not found", detail: str | None = None) -> None:
        super().__init__(message)
        self.message: str = message
        self.detail: str | None = detail


class InvalidInputError(Exception):
    """
    Raised when the caller supplies bad / malformed input data.

    HTTP status: 400 Bad Request
    """

    def __init__(self, message: str = "Invalid input", detail: str | None = None) -> None:
        super().__init__(message)
        self.message: str = message
        self.detail: str | None = detail


class DatabaseConnectionError(Exception):
    """
    Raised when the application cannot reach the database.

    HTTP status: 503 Service Unavailable
    """

    def __init__(
        self,
        message: str = "Database connection failed",
        detail: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message: str = message
        self.detail: str | None = detail


class EvaluationServiceError(Exception):
    """
    Raised when the AI evaluation service fails or is unreachable.

    HTTP status: 502 Bad Gateway
    """

    def __init__(
        self,
        message: str = "Evaluation service error",
        detail: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message: str = message
        self.detail: str | None = detail
