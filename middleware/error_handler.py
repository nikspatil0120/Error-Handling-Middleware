"""
error_handler.py
----------------
Global FastAPI middleware that catches ALL unhandled exceptions.

Guarantees:
  - The server never crashes due to an unhandled exception.
  - Every error is logged with a full traceback.
  - Every error response is a structured JSON body:
      {"success": false, "error": "<message>", "code": 500}
"""

import json
import logging
import traceback

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

# Re-use the root logger configured in main.py
logger = logging.getLogger(__name__)


class GlobalErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Starlette/FastAPI middleware that wraps every request in a try/except.

    If an exception escapes all route-level handlers this middleware:
      1. Logs the full traceback so engineers can debug it.
      2. Returns a 500 JSON response instead of letting the server crash.
    """

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        try:
            # Pass the request down the middleware stack / to the route handler
            response = await call_next(request)
            return response

        except Exception as exc:  # noqa: BLE001  (intentional broad catch)
            # Build a readable traceback string for the log
            tb = traceback.format_exc()

            logger.error(
                "Unhandled exception on %s %s\n%s",
                request.method,
                request.url.path,
                tb,
            )

            # Build a structured JSON error body
            error_body = json.dumps(
                {
                    "success": False,
                    "error": str(exc) or "Internal server error",
                    "code": 500,
                }
            )

            return Response(
                content=error_body,
                status_code=500,
                media_type="application/json",
            )
