"""
retry_handler.py
----------------
A simple, synchronous retry utility for the AI Voice Interview Backend.

Usage
-----
    from retry_handler import retry

    result = retry(my_function, retries=3, delay_seconds=1)

Rules
-----
  - Calls `func()` up to `retries` times.
  - Logs each attempt number.
  - If every attempt raises an exception the *original* exception is re-raised.
  - `delay_seconds` defaults to 0 so unit tests run instantly.
"""

import logging
import time
from typing import Any, Callable

logger = logging.getLogger(__name__)


def retry(
    func: Callable[[], Any],
    retries: int = 3,
    delay_seconds: float = 0,
) -> Any:
    """
    Retry `func` up to `retries` times.

    Parameters
    ----------
    func : Callable[[], Any]
        A zero-argument callable to execute.  Wrap calls with arguments
        using a lambda or functools.partial before passing here.
    retries : int
        Maximum number of attempts (default 3).
    delay_seconds : float
        Seconds to wait between attempts (default 0).

    Returns
    -------
    Any
        The return value of `func` on the first successful call.

    Raises
    ------
    Exception
        The exception raised by the last failed attempt.
    """
    last_exception: Exception | None = None

    for attempt in range(1, retries + 1):
        try:
            logger.info("Retry attempt %d / %d", attempt, retries)
            result = func()
            logger.info("Attempt %d succeeded.", attempt)
            return result

        except Exception as exc:  # noqa: BLE001
            last_exception = exc
            logger.warning(
                "Attempt %d / %d failed: %s",
                attempt,
                retries,
                exc,
            )

            # Wait before the next attempt (skip on the last one)
            if delay_seconds > 0 and attempt < retries:
                time.sleep(delay_seconds)

    # All attempts exhausted — re-raise the original exception
    logger.error("All %d retry attempts failed.", retries)
    raise last_exception  # type: ignore[misc]
