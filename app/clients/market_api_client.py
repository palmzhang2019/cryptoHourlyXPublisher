"""Client for API A: market price and feature log."""
from typing import List

import httpx

from app.config import (
    MARKET_API_BASE_URL,
    MARKET_API_FILE_SUFFIX,
    MARKET_API_FETCH_N,
)
from app.logger import get_logger
from app.utils.retry_utils import with_retry

logger = get_logger(__name__)


class MarketApiClient:
    """Fetch raw market log lines from API A."""

    def __init__(
        self,
        base_url: str | None = None,
        file_suffix: str | None = None,
    ):
        self.base_url = (base_url or MARKET_API_BASE_URL).rstrip("/")
        self.file_suffix = file_suffix or MARKET_API_FILE_SUFFIX

    def _url(self, symbol: str, n: int) -> str:
        file_name = f"{symbol}{self.file_suffix}"
        return f"{self.base_url}/api/log?file={file_name}&n={n}"

    @with_retry(max_attempts=3)
    def fetch_raw_market_lines(
        self,
        symbol: str,
        n: int | None = None,
    ) -> list[str]:
        """
        Request /api/log and return the 'lines' array from JSON.
        Parsing is done in parser, not here.
        """
        n = n or MARKET_API_FETCH_N
        url = self._url(symbol, n)
        logger.debug("Fetching market lines", url=url)
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        lines = data.get("lines") or data.get("line_count")
        if isinstance(lines, int):
            lines = data.get("lines", [])
        if not isinstance(lines, list):
            return []
        return [str(line) for line in lines]
