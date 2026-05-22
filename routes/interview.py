"""
interview.py
------------
Demo routes for Task 17 — Error Handling Middleware.

Routes
------
GET /test/session      — raises SessionNotFoundError  (→ 404)
GET /test/database     — raises DatabaseConnectionError (→ 503)
GET /test/retry        — calls retry() on a failing function; shows log output
GET /interview/evaluate — cascading failure demo with graceful fallback
"""

import logging

from fastapi import APIRouter

from exceptions.custom_exceptions import (
    DatabaseConnectionError,
    EvaluationServiceError,
    SessionNotFoundError,
)
from retry_handler import retry

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Helper: simulated evaluation service
# ---------------------------------------------------------------------------

def _call_evaluation_service() -> dict:
    """
    Simulates an AI evaluation service that is currently broken.
    Always raises EvaluationServiceError so we can demo the fallback.
    """
    raise EvaluationServiceError(
        message="AI evaluation service is unreachable",
        detail="Connection timed out after 5 s",
    )


# ---------------------------------------------------------------------------
# Test routes
# ---------------------------------------------------------------------------

@router.get("/test/session")
def test_session_not_found() -> dict:
    """
    Deliberately raises SessionNotFoundError to demonstrate the 404 handler.
    """
    logger.info("Route /test/session — raising SessionNotFoundError")
    raise SessionNotFoundError(
        message="Session 'abc-123' does not exist",
        detail="No record found in the sessions table for id='abc-123'",
    )


@router.get("/test/database")
def test_database_error() -> dict:
    """
    Deliberately raises DatabaseConnectionError to demonstrate the 503 handler.
    """
    logger.info("Route /test/database — raising DatabaseConnectionError")
    raise DatabaseConnectionError(
        message="Cannot connect to PostgreSQL",
        detail="Host 'db.internal' refused the connection on port 5432",
    )


@router.get("/test/retry")
def test_retry() -> dict:
    """
    Calls retry() on a function that always fails.
    All 3 attempts are logged; the final exception is caught here and
    returned as a structured response so the route itself does not crash.
    """
    logger.info("Route /test/retry — starting retry demo")

    attempt_counter = {"count": 0}

    def always_fails() -> None:
        attempt_counter["count"] += 1
        raise RuntimeError(f"Simulated failure on attempt {attempt_counter['count']}")

    try:
        retry(always_fails, retries=3, delay_seconds=0)
    except RuntimeError as exc:
        logger.warning("retry() exhausted all attempts: %s", exc)
        return {
            "success": False,
            "error": str(exc),
            "code": 500,
            "note": "All 3 retry attempts failed — check the server logs for details",
        }

    # Should never reach here in this demo
    return {"success": True, "note": "Unexpected success"}


# ---------------------------------------------------------------------------
# Cascading failure demo
# ---------------------------------------------------------------------------

@router.get("/interview/evaluate")
def evaluate_interview() -> dict:
    """
    Cascading failure protection demo.

    Tries to call the evaluation service.
    If EvaluationServiceError is raised the route catches it, logs a warning,
    and returns a safe fallback response — the system keeps running normally.
    """
    logger.info("Route /interview/evaluate — calling evaluation service")

    try:
        result = _call_evaluation_service()
        return {"success": True, **result}

    except EvaluationServiceError as exc:
        # One module failed — log it but do NOT let it crash the whole system
        logger.warning(
            "EvaluationServiceError caught in /interview/evaluate — "
            "returning fallback response. Detail: %s",
            exc.detail,
        )
        return {
            "success": True,
            "score": 0,
            "feedback": "Evaluation temporarily unavailable",
        }
