"""
main.py
-------
Entry point for the AI Voice Interview Backend — Task 17: Error Handling.

Responsibilities
----------------
1. Configure the Python logging module (format, level).
2. Create the FastAPI application.
3. Register the global error-handling middleware.
4. Register per-exception HTTP handlers for all 4 custom exceptions.
5. Mount the interview router.
"""

import logging
import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from exceptions.custom_exceptions import (
    DatabaseConnectionError,
    EvaluationServiceError,
    InvalidInputError,
    SessionNotFoundError,
)
from middleware.error_handler import GlobalErrorHandlerMiddleware
from routes.interview import router as interview_router

# ---------------------------------------------------------------------------
# 1. Logging configuration
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s] %(asctime)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 2. FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="AI Voice Interview Backend — Task 17",
    description="Centralized error handling framework demo",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# 3. Global middleware (catches anything that slips past the handlers below)
# ---------------------------------------------------------------------------

app.add_middleware(GlobalErrorHandlerMiddleware)

# ---------------------------------------------------------------------------
# 4. Per-exception handlers
# ---------------------------------------------------------------------------

@app.exception_handler(SessionNotFoundError)
async def session_not_found_handler(request: Request, exc: SessionNotFoundError) -> JSONResponse:
    """Maps SessionNotFoundError → 404."""
    logger.error(
        "SessionNotFoundError on %s %s: %s\n%s",
        request.method,
        request.url.path,
        exc.message,
        traceback.format_exc(),
    )
    return JSONResponse(
        status_code=404,
        content={"success": False, "error": exc.message, "code": 404},
    )


@app.exception_handler(InvalidInputError)
async def invalid_input_handler(request: Request, exc: InvalidInputError) -> JSONResponse:
    """Maps InvalidInputError → 400."""
    logger.error(
        "InvalidInputError on %s %s: %s\n%s",
        request.method,
        request.url.path,
        exc.message,
        traceback.format_exc(),
    )
    return JSONResponse(
        status_code=400,
        content={"success": False, "error": exc.message, "code": 400},
    )


@app.exception_handler(DatabaseConnectionError)
async def database_connection_handler(
    request: Request, exc: DatabaseConnectionError
) -> JSONResponse:
    """Maps DatabaseConnectionError → 503."""
    logger.error(
        "DatabaseConnectionError on %s %s: %s\n%s",
        request.method,
        request.url.path,
        exc.message,
        traceback.format_exc(),
    )
    return JSONResponse(
        status_code=503,
        content={"success": False, "error": exc.message, "code": 503},
    )


@app.exception_handler(EvaluationServiceError)
async def evaluation_service_handler(
    request: Request, exc: EvaluationServiceError
) -> JSONResponse:
    """Maps EvaluationServiceError → 502."""
    logger.error(
        "EvaluationServiceError on %s %s: %s\n%s",
        request.method,
        request.url.path,
        exc.message,
        traceback.format_exc(),
    )
    return JSONResponse(
        status_code=502,
        content={"success": False, "error": exc.message, "code": 502},
    )


# ---------------------------------------------------------------------------
# 5. Routers
# ---------------------------------------------------------------------------

app.include_router(interview_router)

# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health")
def health_check() -> dict:
    """Simple liveness probe."""
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Dev server entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    logger.info("Starting AI Voice Interview Backend on http://127.0.0.1:8000")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
