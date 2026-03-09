"""Structured hourly summary for LLM and image."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class HourlySummary(BaseModel):
    """Structured summary of market + orderbook for one hour window."""

    symbol: str = ""
    window_start: Optional[datetime] = None
    window_end: Optional[datetime] = None
    # Market
    open_price: float = 0.0
    close_price: float = 0.0
    high_price: float = 0.0
    low_price: float = 0.0
    price_change_pct: float = 0.0
    volume: float = 0.0
    taker_buy_share: Optional[float] = None
    taker_buy_ratio: Optional[float] = None
    open_interest: Optional[float] = None
    oi_delta: Optional[float] = None
    oi_driver: Optional[str] = None
    long_short_ratio: Optional[float] = None
    lsr_log_z: Optional[float] = None
    atrp14: Optional[float] = None
    adx14: Optional[float] = None
    rsi14: Optional[float] = None
    dir_score: Optional[float] = None
    dir_conf: Optional[float] = None
    market_reasons: list[str] = Field(default_factory=list)
    # Orderbook last
    ob_last_mid_last: Optional[float] = None
    ob_last_mid_ret_bps: Optional[float] = None
    ob_last_spread_bps_mean: Optional[float] = None
    ob_last_imb_50_mean: Optional[float] = None
    ob_last_imb_200_mean: Optional[float] = None
    ob_last_wimb_50_mean: Optional[float] = None
    ob_last_wimb_200_mean: Optional[float] = None
    ob_last_liq10_net: Optional[float] = None
    ob_last_liq20_net: Optional[float] = None
    ob_last_impact_buy_bps_mean: Optional[float] = None
    ob_last_impact_sell_bps_mean: Optional[float] = None
    ob_last_wall_net_50_mean: Optional[float] = None
    ob_last_wall_net_200_mean: Optional[float] = None
    ob_last_churn_200_mean: Optional[float] = None
    ob_last_impact_diff_bps: Optional[float] = None
    # Orderbook mean
    ob_mean_spread_bps_mean: Optional[float] = None
    ob_mean_imb_200_mean: Optional[float] = None
    ob_mean_wimb_200_mean: Optional[float] = None
    ob_mean_liq20_net: Optional[float] = None
    ob_mean_wall_net_200_mean: Optional[float] = None
    ob_mean_churn_200_mean: Optional[float] = None
    # Levels
    lvl_res_wall: Optional[float] = None
    lvl_sup_wall: Optional[float] = None
    # Interpreted labels
    momentum_label: str = ""
    liquidity_label: str = ""
    orderbook_bias_label: str = ""
    key_signals: list[str] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)
    one_line_data_summary: str = ""
