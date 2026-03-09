"""Market feature data from API A (market log)."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MarketFeatureData(BaseModel):
    """Parsed H1 (or M30) bar from market log line."""

    timeframe: str = Field(..., description="e.g. H1, M30")
    tokyo_now: Optional[datetime] = None
    symbol: str = ""
    bar_ts: Optional[datetime] = None
    open: float = 0.0
    high: float = 0.0
    low: float = 0.0
    close: float = 0.0
    volume: float = 0.0
    taker_buy_share: Optional[float] = None
    taker_buy_ratio: Optional[float] = None
    open_interest: Optional[float] = None
    oi_d: Optional[float] = None
    oi_d_z: Optional[float] = None
    oi_driver: Optional[str] = None
    long_short_ratio: Optional[float] = None
    lsr_log_z: Optional[float] = None
    tag_ls_extreme_long: Optional[int] = None
    tag_ls_extreme_short: Optional[int] = None
    atrp14: Optional[float] = None
    adx14: Optional[float] = None
    rsi14: Optional[float] = None
    dir_score: Optional[float] = None
    dir_conf: Optional[float] = None
    reasons: list[str] = Field(default_factory=list)
