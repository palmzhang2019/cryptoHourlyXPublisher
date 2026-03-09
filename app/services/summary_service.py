"""Build HourlySummary from aligned market + orderbook; add interpreted labels."""
from datetime import datetime
from typing import Optional

from app.config import BAR_TS_TOLERANCE_SECONDS
from app.logger import get_logger
from app.models.market_models import MarketFeatureData
from app.models.orderbook_models import OrderBookFeatureData
from app.models.summary_models import HourlySummary
from app.parsers.market_log_parser import (
    parse_market_log_response,
    find_h1_bar_for_window,
)
from app.utils.time_utils import TOKYO

logger = get_logger(__name__)


def _find_ob_bar_for_window(
    records: list[OrderBookFeatureData],
    start_time: datetime,
    tolerance_seconds: int,
) -> Optional[OrderBookFeatureData]:
    """Find orderbook bar with bar_ts == start_time or closest within tolerance."""
    if not records:
        return None
    start_time = start_time.replace(tzinfo=TOKYO) if start_time.tzinfo is None else start_time
    for r in records:
        if r.bar_ts is None:
            continue
        r_ts = r.bar_ts.replace(tzinfo=TOKYO) if r.bar_ts.tzinfo is None else r.bar_ts
        if r_ts == start_time:
            return r
    best: Optional[OrderBookFeatureData] = None
    best_diff = float("inf")
    for r in records:
        if r.bar_ts is None:
            continue
        r_ts = r.bar_ts.replace(tzinfo=TOKYO) if r.bar_ts.tzinfo is None else r.bar_ts
        diff = abs((r_ts - start_time).total_seconds())
        if diff <= tolerance_seconds and diff < best_diff:
            best_diff = diff
            best = r
    return best


def _momentum_label(m: MarketFeatureData) -> str:
    if m.adx14 is not None and m.adx14 >= 25:
        trend = "strong trend"
    else:
        trend = "weak trend"
    if m.rsi14 is not None:
        if m.rsi14 >= 70:
            rsi = "RSI overbought"
        elif m.rsi14 <= 30:
            rsi = "RSI oversold"
        else:
            rsi = f"RSI {m.rsi14:.0f}"
    else:
        rsi = ""
    return f"{trend}; {rsi}".strip("; ")


def _liquidity_label(ob: OrderBookFeatureData | None) -> str:
    if ob is None:
        return "n/a"
    spread = ob.ob_last_spread_bps_mean or ob.ob_mean_spread_bps_mean
    if spread is not None:
        if spread < 0.02:
            return "tight spread"
        return "wider spread"
    return "n/a"


def _orderbook_bias_label(ob: OrderBookFeatureData | None) -> str:
    if ob is None:
        return "n/a"
    imb = ob.ob_last_imb_200_mean or ob.ob_last_wimb_200_mean
    if imb is None:
        return "neutral"
    if imb > 0.1:
        return "bid-side bias"
    if imb < -0.1:
        return "ask-side bias"
    return "neutral"


def _key_signals(m: MarketFeatureData, ob: OrderBookFeatureData | None) -> list[str]:
    signals = []
    if m.taker_buy_ratio is not None:
        if m.taker_buy_ratio >= 1.2:
            signals.append("taker_buy_ratio buy-side")
        elif m.taker_buy_ratio <= 0.83:
            signals.append("taker_buy_ratio sell-side")
    if m.oi_driver:
        signals.append(m.oi_driver)
    if m.adx14 is not None and m.adx14 >= 25:
        signals.append("ADX strong trend")
    if ob and ob.ob_last_impact_diff_bps is not None:
        if ob.ob_last_impact_diff_bps < -0.002:
            signals.append("sell impact higher")
        elif ob.ob_last_impact_diff_bps > 0.002:
            signals.append("buy impact higher")
    return signals


def _risk_flags(m: MarketFeatureData) -> list[str]:
    flags = []
    if m.rsi14 is not None:
        if m.rsi14 >= 70:
            flags.append("RSI overbought")
        elif m.rsi14 <= 30:
            flags.append("RSI oversold")
    if m.tag_ls_extreme_long:
        flags.append("extreme long positioning")
    if m.tag_ls_extreme_short:
        flags.append("extreme short positioning")
    return flags


def _one_line_summary(
    m: MarketFeatureData,
    ob: OrderBookFeatureData | None,
    price_change_pct: float,
) -> str:
    parts = [f"Price {price_change_pct:+.2f}%"]
    if m.taker_buy_ratio is not None:
        parts.append(f"taker_ratio={m.taker_buy_ratio:.2f}")
    if m.oi_driver:
        parts.append(m.oi_driver)
    if ob and ob.ob_last_imb_200_mean is not None:
        parts.append(f"ob_imb={ob.ob_last_imb_200_mean:.2f}")
    return "; ".join(parts)


class SummaryService:
    """Build HourlySummary from aligned market and orderbook bars."""

    def __init__(self, tolerance_seconds: int | None = None):
        self.tolerance_seconds = tolerance_seconds or BAR_TS_TOLERANCE_SECONDS

    def build_summary(
        self,
        market_lines: list[str],
        orderbook_list: list[OrderBookFeatureData],
        symbol: str,
        start_time: datetime,
        end_time: datetime,
    ) -> Optional[HourlySummary]:
        """
        Parse H1 from market_lines, find bar for start_time; find matching ob bar.
        Merge into HourlySummary with interpreted labels.
        """
        records = parse_market_log_response(market_lines)
        m = find_h1_bar_for_window(
            records,
            start_time,
            end_time,
            tolerance_seconds=self.tolerance_seconds,
        )
        if m is None:
            logger.warning("No H1 bar found for window {} {}", start_time, symbol)
            return None
        ob = _find_ob_bar_for_window(
            orderbook_list,
            start_time,
            self.tolerance_seconds,
        )
        if ob is None:
            logger.warning("No orderbook bar found for window {} {}", start_time, symbol)

        price_change_pct = 0.0
        if m.open and m.open != 0:
            price_change_pct = ((m.close - m.open) / m.open) * 100

        summary = HourlySummary(
            symbol=symbol,
            window_start=start_time,
            window_end=end_time,
            open_price=m.open,
            close_price=m.close,
            high_price=m.high,
            low_price=m.low,
            price_change_pct=price_change_pct,
            volume=m.volume,
            taker_buy_share=m.taker_buy_share,
            taker_buy_ratio=m.taker_buy_ratio,
            open_interest=m.open_interest,
            oi_delta=m.oi_d,
            oi_driver=m.oi_driver,
            long_short_ratio=m.long_short_ratio,
            lsr_log_z=m.lsr_log_z,
            atrp14=m.atrp14,
            adx14=m.adx14,
            rsi14=m.rsi14,
            dir_score=m.dir_score,
            dir_conf=m.dir_conf,
            market_reasons=m.reasons or [],
            ob_last_mid_last=ob.ob_last_mid_last if ob else None,
            ob_last_mid_ret_bps=ob.ob_last_mid_ret_bps if ob else None,
            ob_last_spread_bps_mean=ob.ob_last_spread_bps_mean if ob else None,
            ob_last_imb_50_mean=ob.ob_last_imb_50_mean if ob else None,
            ob_last_imb_200_mean=ob.ob_last_imb_200_mean if ob else None,
            ob_last_wimb_50_mean=ob.ob_last_wimb_50_mean if ob else None,
            ob_last_wimb_200_mean=ob.ob_last_wimb_200_mean if ob else None,
            ob_last_liq10_net=ob.ob_last_liq10_net if ob else None,
            ob_last_liq20_net=ob.ob_last_liq20_net if ob else None,
            ob_last_impact_buy_bps_mean=ob.ob_last_impact_buy_bps_mean if ob else None,
            ob_last_impact_sell_bps_mean=ob.ob_last_impact_sell_bps_mean if ob else None,
            ob_last_wall_net_50_mean=ob.ob_last_wall_net_50_mean if ob else None,
            ob_last_wall_net_200_mean=ob.ob_last_wall_net_200_mean if ob else None,
            ob_last_churn_200_mean=ob.ob_last_churn_200_mean if ob else None,
            ob_last_impact_diff_bps=ob.ob_last_impact_diff_bps if ob else None,
            ob_mean_spread_bps_mean=ob.ob_mean_spread_bps_mean if ob else None,
            ob_mean_imb_200_mean=ob.ob_mean_imb_200_mean if ob else None,
            ob_mean_wimb_200_mean=ob.ob_mean_wimb_200_mean if ob else None,
            ob_mean_liq20_net=ob.ob_mean_liq20_net if ob else None,
            ob_mean_wall_net_200_mean=ob.ob_mean_wall_net_200_mean if ob else None,
            ob_mean_churn_200_mean=ob.ob_mean_churn_200_mean if ob else None,
            lvl_res_wall=ob.lvl_res_wall if ob else None,
            lvl_sup_wall=ob.lvl_sup_wall if ob else None,
            momentum_label=_momentum_label(m),
            liquidity_label=_liquidity_label(ob),
            orderbook_bias_label=_orderbook_bias_label(ob),
            key_signals=_key_signals(m, ob),
            risk_flags=_risk_flags(m),
            one_line_data_summary=_one_line_summary(m, ob, price_change_pct),
        )
        return summary
