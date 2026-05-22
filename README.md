# Task 17 — Error Handling Middleware

## Overview

This module implements a **centralized error handling framework** for the AI Voice Interview Backend System. The goal is to ensure that no unhandled exception can crash the server, every error is logged with a full traceback, and every error response is a consistent JSON structure.

---

## Project Structure

```
TASK_17/
├── main.py                        # App entry point, logging setup, exception handlers
├── retry_handler.py               # retry() utility function
├── test_errors.py                 # Standalone test script (no server required)
├── TASK17_ERROR_HANDLING.md       # This file
├── middleware/
│   ├── __init__.py
│   └── error_handler.py           # GlobalErrorHandlerMiddleware
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py       # 4 custom exception classes
└── routes/
    ├── __init__.py
    └── interview.py               # Demo routes
```

---

## Custom Exceptions

All custom exceptions live in `exceptions/custom_exceptions.py`. Each stores a `message` (required) and an optional `detail` field for extra context.

| Exception Class          | HTTP Status | When to Use                                              |
|--------------------------|-------------|----------------------------------------------------------|
| `SessionNotFoundError`   | 404         | A requested interview session ID does not exist          |
| `InvalidInputError`      | 400         | The caller sent malformed or missing input data          |
| `DatabaseConnectionError`| 503         | The application cannot reach the database                |
| `EvaluationServiceError` | 502         | The AI evaluation service failed or is unreachable       |

### Example

```python
from exceptions.custom_exceptions import SessionNotFoundError

raise SessionNotFoundError(
    message="Session 'abc-123' does not exist",
    detail="No record found in the sessions table",
)
```

---

## Global Error Handler Middleware

**File:** `middleware/error_handler.py`

`GlobalErrorHandlerMiddleware` wraps every incoming request in a `try/except`. If an exception escapes all route-level handlers it:

1. Logs the full traceback using the Python `logging` module.
2. Returns a structured 500 JSON response — the server **never crashes**.

```json
{
  "success": false,
  "error": "Something went wrong",
  "code": 500
}
```

The middleware is registered in `main.py` via:

```python
app.add_middleware(GlobalErrorHandlerMiddleware)
```

---

## Per-Exception HTTP Handlers

Registered in `main.py` using FastAPI's `@app.exception_handler()` decorator. Each handler logs the error and returns the standard JSON shape.

| Exception                 | Handler function                  | Status |
|---------------------------|-----------------------------------|--------|
| `SessionNotFoundError`    | `session_not_found_handler`       | 404    |
| `InvalidInputError`       | `invalid_input_handler`           | 400    |
| `DatabaseConnectionError` | `database_connection_handler`     | 503    |
| `EvaluationServiceError`  | `evaluation_service_handler`      | 502    |

All responses follow this shape:

```json
{
  "success": false,
  "error": "<human-readable message>",
  "code": <http_status_code>
}
```

---

## Retry Handler

**File:** `retry_handler.py`

```python
def retry(func: Callable, retries: int = 3, delay_seconds: float = 0) -> Any
```

| Parameter       | Default | Description                                      |
|-----------------|---------|--------------------------------------------------|
| `func`          | —       | Zero-argument callable to execute                |
| `retries`       | `3`     | Maximum number of attempts                       |
| `delay_seconds` | `0`     | Seconds to wait between attempts (0 = no wait)   |

**Behaviour:**
- Calls `func()` up to `retries` times.
- Logs each attempt number at `INFO` level.
- Logs each failure at `WARNING` level.
- If all attempts fail, re-raises the **original** exception.
- `delay_seconds=0` (default) makes unit tests run instantly.

### Example

```python
from retry_handler import retry

def fetch_data():
    # ... might raise an exception
    return requests.get("https://api.example.com/data").json()

result = retry(fetch_data, retries=3, delay_seconds=2)
```

---

## Cascading Failure Protection

**File:** `routes/interview.py` — route `GET /interview/evaluate`

A cascading failure occurs when one broken service takes down the entire system. This route demonstrates how to prevent that:

```python
try:
    result = _call_evaluation_service()   # might raise EvaluationServiceError
    return {"success": True, **result}
except EvaluationServiceError as exc:
    logger.warning("Evaluation service failed — returning fallback")
    return {
        "success": True,
        "score": 0,
        "feedback": "Evaluation temporarily unavailable",
    }
```

The evaluation service failing does **not** propagate an error to the client. The route returns a safe fallback response and the rest of the system continues operating normally.

---

## Logging Setup

Configured in `main.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s] %(asctime)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
```

Sample log output:

```
[INFO] 2026-05-22 10:00:01 — Retry attempt 1 / 3
[WARNING] 2026-05-22 10:00:01 — Attempt 1 / 3 failed: Simulated failure
[ERROR] 2026-05-22 10:00:01 — SessionNotFoundError on GET /test/session: Session 'abc-123' does not exist
```

---

## API Endpoints

| Method | Path                  | Description                                              | Expected Response         |
|--------|-----------------------|----------------------------------------------------------|---------------------------|
| GET    | `/health`             | Liveness probe                                           | `{"status": "ok"}`        |
| GET    | `/test/session`       | Raises `SessionNotFoundError`                            | 404 JSON error            |
| GET    | `/test/database`      | Raises `DatabaseConnectionError`                         | 503 JSON error            |
| GET    | `/test/retry`         | Runs `retry()` on a failing function; shows log output   | 500 JSON (all fail)       |
| GET    | `/interview/evaluate` | Cascading failure demo — returns fallback on error       | 200 with fallback payload |

---

## How to Run

### Prerequisites

```bash
pip install fastapi uvicorn
```

### Start the server

```bash
cd TASK_17
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Interactive API docs are available at: http://127.0.0.1:8000/docs

### Test the endpoints manually

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/test/session
curl http://127.0.0.1:8000/test/database
curl http://127.0.0.1:8000/test/retry
curl http://127.0.0.1:8000/interview/evaluate
```

### Run the standalone test script

No server required — runs entirely in-process:

```bash
cd TASK_17
python test_errors.py
```

Expected output:

```
============================================================
Task 17 — Error Handling Middleware: Test Suite
============================================================
[PASS] retry() succeeds on 3rd attempt
[PASS] retry() raises after 3 failures
[PASS] SessionNotFoundError can be raised and caught
[PASS] InvalidInputError can be raised and caught
[PASS] DatabaseConnectionError can be raised and caught
[PASS] Cascading fallback returns safe dict on EvaluationServiceError
============================================================
Results: 6 passed, 0 failed out of 6 tests
============================================================
```
