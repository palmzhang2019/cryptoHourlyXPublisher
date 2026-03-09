"""Orderbook feature data from API B."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class OrderBookFeatureData(BaseModel):
    """Single 1h orderbook feature record from API B."""

    ts_ms: int = 0
    ts_tokyo: Optional[datetime] = None
    window: str = "1h"
    symbol: str = ""
    bar_ts: Optional[datetime] = None
    src_counts: Optional[dict[str, int]] = None
    ob_last_n: Optional[int] = None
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
    ob_last_wall_bid_d50_min: Optional[float] = None
    ob_last_wall_ask_d50_min: Optional[float] = None
    ob_last_churn_200_mean: Optional[float] = None
    ob_last_impact_diff_bps: Optional[float] = None
    ob_last_near_bid_wall_px: Optional[float] = None
    ob_last_near_ask_wall_px: Optional[float] = None
    ob_mean_spread_bps_mean: Optional[float] = None
    ob_mean_imb_200_mean: Optional[float] = None
    ob_mean_wimb_200_mean: Optional[float] = None
    ob_mean_liq20_net: Optional[float] = None
    ob_mean_impact_buy_bps_mean: Optional[float] = None
    ob_mean_impact_sell_bps_mean: Optional[float] = None
    ob_mean_wall_net_200_mean: Optional[float] = None
    ob_mean_churn_200_mean: Optional[float] = None
    ob_p90abs_imb_200_mean: Optional[float] = None
    ob_p90abs_wall_net_200_mean: Optional[float] = None
    ob_p90abs_liq20_net: Optional[float] = None
    ob_ask_wall_bps_mode: Optional[float] = None
    ob_ask_wall_persist: Optional[int] = None
    ob_bid_wall_bps_mode: Optional[float] = None
    ob_bid_wall_persist: Optional[int] = None
    ob_ask_wall_px_mode: Optional[float] = None
    ob_bid_wall_px_mode: Optional[float] = None
    lvl_res_wall: Optional[float] = None
    lvl_sup_wall: Optional[float] = None

    model_config = {"extra": "allow"}
