"""Retry decorators using tenacity."""
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

# Retry on common transient errors
RETRY_EXCEPTIONS = (ConnectionError, TimeoutError, Exception)


def with_retry(
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
):
    """Decorator: retry on connection/timeout/general errors with exponential backoff."""
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=min_wait, max=max_wait),
        retry=retry_if_exception_type(RETRY_EXCEPTIONS),
        reraise=True,
    )
