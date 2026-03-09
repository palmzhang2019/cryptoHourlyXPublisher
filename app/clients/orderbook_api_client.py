"""Client for API B: orderbook feature history."""
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx

from app.config import (
    ORDERBOOK_API_BASE_URL,
    ORDERBOOK_DEFAULT_WINDOW,
    ORDERBOOK_API_FETCH_N,
)
from app.logger import get_logger
from app.models.orderbook_models import OrderBookFeatureData
from app.utils.retry_utils import with_retry

logger = get_logger(__name__)
TOKYO = ZoneInfo("Asia/Tokyo")


def _parse_ob_datetime(v: str | None) -> datetime | None:
    if not v:
        return None
    try:
        # 2026-03-07T12:00:00+09:00 -> fromisoformat
        s = str(v).replace("+09:00", "+09:00").strip()
        return datetime.fromisoformat(s)
    except Exception:
        return None


class OrderbookApiClient:
    """Fetch orderbook history from API B and return list of OrderBookFeatureData."""

    def __init__(
        self,
        base_url: str | None = None,
    ):
        self.base_url = (base_url or ORDERBOOK_API_BASE_URL).rstrip("/")

    def _url(self, symbol: str, window: str, n: int) -> str:
        return f"{self.base_url}/history?symbol={symbol}&window={window}&n={n}"

    @with_retry(max_attempts=3)
    def fetch_orderbook_history(
        self,
        symbol: str,
        window: str | None = None,
        n: int | None = None,
    ) -> list[OrderBookFeatureData]:
        """Request /history and return data as list of OrderBookFeatureData."""
        window = window or ORDERBOOK_DEFAULT_WINDOW
        n = n or ORDERBOOK_API_FETCH_N
        url = self._url(symbol, window, n)
        logger.debug("Fetching orderbook history", url=url)
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        raw_list = data.get("data") or []
        result: list[OrderBookFeatureData] = []
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            # Parse bar_ts and ts_tokyo
            item = dict(item)
            for key in ("bar_ts", "ts_tokyo"):
                if key in item and isinstance(item[key], str):
                    item[key] = _parse_ob_datetime(item[key])
            try:
                result.append(OrderBookFeatureData.model_validate(item))
            except Exception as e:
                logger.warning("Skip invalid orderbook row: {}", e)
        return result
