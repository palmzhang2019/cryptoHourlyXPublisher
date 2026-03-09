"""Fetch market lines and orderbook data; supports USE_MOCK_DATA."""
from datetime import datetime
from zoneinfo import ZoneInfo

from app.clients.market_api_client import MarketApiClient
from app.clients.orderbook_api_client import OrderbookApiClient
from app.config import (
    USE_MOCK_DATA,
    MARKET_API_FETCH_N,
    ORDERBOOK_DEFAULT_WINDOW,
    ORDERBOOK_API_FETCH_N,
)
from app.logger import get_logger
from app.models.market_models import MarketFeatureData
from app.models.orderbook_models import OrderBookFeatureData
from app.parsers.market_log_parser import parse_market_log_response

logger = get_logger(__name__)
TOKYO = ZoneInfo("Asia/Tokyo")


def _mock_market_lines(symbol: str, n: int) -> list[str]:
    """Return mock H1 log lines for testing."""
    # One H1 line with bar_ts = last full hour
    from datetime import timedelta
    now = datetime.now(TOKYO)
    hour_start = (now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=1))
    bar_ts_str = hour_start.strftime("%Y-%m-%d %H:%M:%S+09:00")
    line = (
        f"[H1] tokyo_now={now.strftime('%Y-%m-%d %H:%M:%S+09:00')} symbol={symbol} bar_ts={bar_ts_str} "
        f"open=68000.0 high=68200.0 low=67900.0 close=68100.0 volume=1500.5 "
        f"taker_buy_share=0.56 taker_buy_ratio=1.28 openInterest=6600000000.0 oi_d=+1000000.0 oi_d_z=0.1 "
        f"oi_driver=OI_UP_BUY_DRIVEN longShortRatio=0.9 lsr_log_z=-1.5 tag_ls_extreme_long=0 tag_ls_extreme_short=0 "
        f"atrp14=0.008 adx14=28.0 rsi14=58.0 dir_score=-0.1 dir_conf=10.0 "
        f"reasons=['taker_buy_ratio_buy_dom(>=1.20)', 'adx_strong(>=25)']"
    )
    return [line]


def _mock_orderbook_list(symbol: str, window: str, n: int) -> list[OrderBookFeatureData]:
    """Return mock orderbook records for testing."""
    from datetime import timedelta
    now = datetime.now(TOKYO)
    hour_start = (now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=1))
    bar_ts_str = hour_start.strftime("%Y-%m-%dT%H:%M:%S+09:00")
    rec = OrderBookFeatureData(
        ts_ms=int(hour_start.timestamp() * 1000),
        ts_tokyo=hour_start,
        window=window or "1h",
        symbol=symbol,
        bar_ts=hour_start,
        ob_last_mid_last=68100.0,
        ob_last_mid_ret_bps=-5.0,
        ob_last_spread_bps_mean=0.018,
        ob_last_imb_200_mean=0.05,
        ob_last_wimb_200_mean=0.04,
        ob_last_liq20_net=50.0,
        ob_last_wall_net_200_mean=0.2,
        ob_last_impact_diff_bps=-0.003,
        lvl_res_wall=68200.0,
        lvl_sup_wall=67900.0,
    )
    # Set bar_ts from string for consistency
    try:
        rec.bar_ts = datetime.fromisoformat(bar_ts_str.replace("+09:00", "+09:00"))
    except Exception:
        rec.bar_ts = hour_start
    return [rec]


class FetchService:
    """Fetch market lines and orderbook; when USE_MOCK_DATA return mock data."""

    def __init__(
        self,
        market_client: MarketApiClient | None = None,
        orderbook_client: OrderbookApiClient | None = None,
        use_mock: bool | None = None,
    ):
        self.market_client = market_client or MarketApiClient()
        self.orderbook_client = orderbook_client or OrderbookApiClient()
        self.use_mock = use_mock if use_mock is not None else USE_MOCK_DATA

    def fetch_market_lines(self, symbol: str, n: int | None = None) -> list[str]:
        """Raw log lines from API A or mock."""
        n = n or MARKET_API_FETCH_N
        if self.use_mock:
            logger.info("FetchService mock: returning mock market lines for {}", symbol)
            return _mock_market_lines(symbol, n)
        return self.market_client.fetch_raw_market_lines(symbol, n)

    def fetch_orderbook(
        self,
        symbol: str,
        window: str | None = None,
        n: int | None = None,
    ) -> list[OrderBookFeatureData]:
        """Orderbook records from API B or mock."""
        window = window or ORDERBOOK_DEFAULT_WINDOW
        n = n or ORDERBOOK_API_FETCH_N
        if self.use_mock:
            logger.info("FetchService mock: returning mock orderbook for {}", symbol)
            return _mock_orderbook_list(symbol, window, n)
        return self.orderbook_client.fetch_orderbook_history(symbol, window, n)
