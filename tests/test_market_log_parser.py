"""Tests for market log parser."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.parsers.market_log_parser import (
    parse_market_log_line,
    parse_market_log_response,
    find_h1_bar_for_window,
)
from app.models.market_models import MarketFeatureData

TOKYO = ZoneInfo("Asia/Tokyo")


def test_parse_market_log_line_returns_none_for_non_h1():
    assert parse_market_log_line("[M30] symbol=BTCUSDT open=1 close=2") is None
    assert parse_market_log_line("") is None
    assert parse_market_log_line("random line") is None


def test_parse_market_log_line_parses_h1():
    line = (
        "[H1] tokyo_now=2026-03-05 20:00:05+0900 symbol=BTCUSDT bar_ts=2026-03-05 19:00:00+09:00 "
        "open=72563.1 high=73539.1 low=72480.6 close=73347.0 volume=13356.23 "
        "taker_buy_share=0.568 taker_buy_ratio=1.313 openInterest=6603561625.37 oi_d=+32117972.75 oi_d_z=+0.61 "
        "oi_driver=OI_UP_BUY_DRIVEN longShortRatio=0.872 lsr_log_z=-2.94 tag_ls_extreme_long=0 tag_ls_extreme_short=1 "
        "atrp14=0.01045 adx14=32.94 rsi14=65.41 dir_score=-0.080 dir_conf=8.0 "
        "reasons=['taker_buy_ratio_buy_dom(>=1.20)', 'oi_driver=OI_UP_BUY_DRIVEN']"
    )
    rec = parse_market_log_line(line)
    assert rec is not None
    assert rec.timeframe == "H1"
    assert rec.symbol == "BTCUSDT"
    assert rec.open == 72563.1
    assert rec.close == 73347.0
    assert rec.volume == 13356.23
    assert rec.taker_buy_ratio == 1.313
    assert rec.adx14 == 32.94
    assert rec.rsi14 == 65.41
    assert "taker_buy_ratio_buy_dom" in (rec.reasons or [])
    assert rec.bar_ts is not None


def test_parse_market_log_response_filters_h1():
    lines = [
        "[M30] symbol=BTC open=1 close=2",
        "[H1] symbol=BTCUSDT bar_ts=2026-03-05 19:00:00+09:00 open=100 high=101 low=99 close=100.5 volume=100",
    ]
    result = parse_market_log_response(lines)
    assert len(result) == 1
    assert result[0].symbol == "BTCUSDT"
    assert result[0].close == 100.5


def test_find_h1_bar_for_window_exact_match():
    bar_ts = datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO)
    rec = MarketFeatureData(
        timeframe="H1",
        symbol="BTCUSDT",
        bar_ts=bar_ts,
        open=100,
        close=101,
    )
    start = datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO)
    end = datetime(2026, 3, 5, 20, 0, 0, tzinfo=TOKYO)
    found = find_h1_bar_for_window([rec], start, end)
    assert found is not None
    assert found.bar_ts == start


def test_find_h1_bar_for_window_closest():
    bar_ts = datetime(2026, 3, 5, 18, 0, 0, tzinfo=TOKYO)
    rec = MarketFeatureData(
        timeframe="H1",
        symbol="BTCUSDT",
        bar_ts=bar_ts,
        open=100,
        close=101,
    )
    start = datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO)
    end = datetime(2026, 3, 5, 20, 0, 0, tzinfo=TOKYO)
    found = find_h1_bar_for_window([rec], start, end, tolerance_seconds=7200)
    assert found is not None
    assert found.bar_ts == bar_ts
