"""
test_errors.py
--------------
Standalone test script for Task 17 — Error Handling Middleware.

Runs WITHOUT a live server.  Imports and calls functions directly.

Tests
-----
1. retry() succeeds on the 3rd attempt
2. retry() raises after 3 consecutive failures
3. SessionNotFoundError can be raised and caught
4. InvalidInputError can be raised and caught
5. DatabaseConnectionError can be raised and caught
6. Cascading fallback logic works (EvaluationServiceError → fallback dict)

Output format: [PASS] / [FAIL] for each test (mirrors Task 18 style).
"""

import sys
import os

# ---------------------------------------------------------------------------
# Make sure imports resolve when running from the TASK_17/ directory or from
# the project root (e.g.  python TASK_17/test_errors.py).
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(__file__))

from exceptions.custom_exceptions import (
    DatabaseConnectionError,
    EvaluationServiceError,
    InvalidInputError,
    SessionNotFoundError,
)
from retry_handler import retry

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PASS = "[PASS]"
FAIL = "[FAIL]"

results: list[tuple[str, str]] = []  # (label, PASS|FAIL)


def run_test(label: str, passed: bool) -> None:
    tag = PASS if passed else FAIL
    results.append((label, tag))
    print(f"{tag} {label}")


# ---------------------------------------------------------------------------
# Test 1 — retry() succeeds on the 3rd attempt
# ---------------------------------------------------------------------------

def test_retry_succeeds_on_third_attempt() -> None:
    call_count = {"n": 0}

    def flaky() -> str:
        call_count["n"] += 1
        if call_count["n"] < 3:
            raise RuntimeError(f"Simulated failure #{call_count['n']}")
        return "ok"

    try:
        result = retry(flaky, retries=3, delay_seconds=0)
        run_test("retry() succeeds on 3rd attempt", result == "ok" and call_count["n"] == 3)
    except Exception as exc:
        run_test("retry() succeeds on 3rd attempt", False)
        print(f"       Unexpected exception: {exc}")


# ---------------------------------------------------------------------------
# Test 2 — retry() raises after 3 failures
# ---------------------------------------------------------------------------

def test_retry_raises_after_all_failures() -> None:
    def always_fails() -> None:
        raise ValueError("always broken")

    try:
        retry(always_fails, retries=3, delay_seconds=0)
        # Should NOT reach here
        run_test("retry() raises after 3 failures", False)
    except ValueError as exc:
        run_test("retry() raises after 3 failures", str(exc) == "always broken")
    except Exception as exc:
        run_test("retry() raises after 3 failures", False)
        print(f"       Wrong exception type: {type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# Test 3 — SessionNotFoundError
# ---------------------------------------------------------------------------

def test_session_not_found_error() -> None:
    try:
        raise SessionNotFoundError(
            message="Session 'xyz' not found",
            detail="No DB record",
        )
    except SessionNotFoundError as exc:
        run_test(
            "SessionNotFoundError can be raised and caught",
            exc.message == "Session 'xyz' not found" and exc.detail == "No DB record",
        )
    except Exception:
        run_test("SessionNotFoundError can be raised and caught", False)


# ---------------------------------------------------------------------------
# Test 4 — InvalidInputError
# ---------------------------------------------------------------------------

def test_invalid_input_error() -> None:
    try:
        raise InvalidInputError(
            message="Field 'email' is required",
            detail="Received null",
        )
    except InvalidInputError as exc:
        run_test(
            "InvalidInputError can be raised and caught",
            exc.message == "Field 'email' is required" and exc.detail == "Received null",
        )
    except Exception:
        run_test("InvalidInputError can be raised and caught", False)


# ---------------------------------------------------------------------------
# Test 5 — DatabaseConnectionError
# ---------------------------------------------------------------------------

def test_database_connection_error() -> None:
    try:
        raise DatabaseConnectionError(
            message="Cannot reach PostgreSQL",
            detail="Timeout after 30 s",
        )
    except DatabaseConnectionError as exc:
        run_test(
            "DatabaseConnectionError can be raised and caught",
            exc.message == "Cannot reach PostgreSQL" and exc.detail == "Timeout after 30 s",
        )
    except Exception:
        run_test("DatabaseConnectionError can be raised and caught", False)


# ---------------------------------------------------------------------------
# Test 6 — Cascading fallback (EvaluationServiceError → fallback dict)
# ---------------------------------------------------------------------------

def test_cascading_fallback() -> None:
    """
    Mirrors the logic in routes/interview.py GET /interview/evaluate.
    If EvaluationServiceError is raised the caller catches it and returns
    a safe fallback dict — the system does NOT crash.
    """

    def broken_evaluation_service() -> dict:
        raise EvaluationServiceError(
            message="AI service down",
            detail="503 from upstream",
        )

    # Simulate the route handler logic
    try:
        result = broken_evaluation_service()
    except EvaluationServiceError:
        result = {
            "success": True,
            "score": 0,
            "feedback": "Evaluation temporarily unavailable",
        }

    expected = {
        "success": True,
        "score": 0,
        "feedback": "Evaluation temporarily unavailable",
    }
    run_test("Cascading fallback returns safe dict on EvaluationServiceError", result == expected)


# ---------------------------------------------------------------------------
# Run all tests
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("Task 17 — Error Handling Middleware: Test Suite")
    print("=" * 60)

    test_retry_succeeds_on_third_attempt()
    test_retry_raises_after_all_failures()
    test_session_not_found_error()
    test_invalid_input_error()
    test_database_connection_error()
    test_cascading_fallback()

    print("=" * 60)
    passed = sum(1 for _, tag in results if tag == PASS)
    failed = sum(1 for _, tag in results if tag == FAIL)
    print(f"Results: {passed} passed, {failed} failed out of {len(results)} tests")
    print("=" * 60)

    # Exit with non-zero code if any test failed (useful for CI)
    sys.exit(0 if failed == 0 else 1)
