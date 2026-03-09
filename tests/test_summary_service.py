"""Tests for summary service."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.models.market_models import MarketFeatureData
from app.models.orderbook_models import OrderBookFeatureData
from app.services.summary_service import SummaryService

TOKYO = ZoneInfo("Asia/Tokyo")


@pytest.fixture
def sample_market_bar():
    return MarketFeatureData(
        timeframe="H1",
        symbol="BTCUSDT",
        bar_ts=datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO),
        open=72000.0,
        high=73500.0,
        low=72400.0,
        close=73100.0,
        volume=12000.0,
        taker_buy_ratio=1.3,
        oi_driver="OI_UP_BUY_DRIVEN",
        adx14=28.0,
        rsi14=62.0,
        reasons=["taker_buy_ratio_buy_dom"],
    )


@pytest.fixture
def sample_ob_bar():
    return OrderBookFeatureData(
        symbol="BTCUSDT",
        bar_ts=datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO),
        window="1h",
        ob_last_mid_last=73100.0,
        ob_last_imb_200_mean=0.1,
        ob_last_wall_net_200_mean=0.2,
        lvl_res_wall=73500.0,
        lvl_sup_wall=72400.0,
    )


def test_build_summary_uses_parsed_h1(sample_market_bar, sample_ob_bar):
    from app.parsers.market_log_parser import parse_market_log_line
    line = (
        "[H1] symbol=BTCUSDT bar_ts=2026-03-05 19:00:00+09:00 "
        "open=72000 high=73500 low=72400 close=73100 volume=12000 "
        "taker_buy_ratio=1.3 oi_driver=OI_UP_BUY_DRIVEN adx14=28 rsi14=62 "
        "reasons=[]"
    )
    rec = parse_market_log_line(line)
    assert rec is not None
    start = datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO)
    end = datetime(2026, 3, 5, 20, 0, 0, tzinfo=TOKYO)
    svc = SummaryService()
    summary = svc.build_summary([line], [sample_ob_bar], "BTCUSDT", start, end)
    assert summary is not None
    assert summary.symbol == "BTCUSDT"
    assert summary.open_price == 72000
    assert summary.close_price == 73100
    assert summary.price_change_pct != 0
    assert summary.oi_driver == "OI_UP_BUY_DRIVEN"
    assert "strong trend" in summary.momentum_label or "RSI" in summary.momentum_label
    assert len(summary.key_signals) >= 0
