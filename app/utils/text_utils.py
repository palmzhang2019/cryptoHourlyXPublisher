"""Text utilities for summaries and tweets."""
import re
from typing import Any


def safe_float(value: Any, default: float = 0.0) -> float:
    """Convert to float or return default."""
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def truncate(text: str, max_len: int = 280, suffix: str = "...") -> str:
    """Truncate text for tweet length."""
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def extract_json_block(text: str) -> str | None:
    """Extract first {...} or [...] block from text."""
    for pattern in [r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", r"\{[^{}]*\}"]:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(0)
    return None
