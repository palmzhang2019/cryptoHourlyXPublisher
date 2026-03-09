"""Parse API A market log lines into MarketFeatureData."""
import re
from datetime import datetime
from typing import Optional

from app.models.market_models import MarketFeatureData
from app.utils.time_utils import TOKYO
from app.utils.text_utils import safe_float


def _parse_datetime(s: str) -> Optional[datetime]:
    """Parse bar_ts or tokyo_now style: 2026-03-05 19:00:00+09:00 or +0900."""
    if not s or not s.strip():
        return None
    s = s.strip()
    # Python %z expects +0900 (no colon); normalize +09:00 -> +0900
    s = re.sub(r"([+-])(\d{2}):(\d{2})$", r"\1\2\3", s)
    for fmt in (
        "%Y-%m-%d %H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
    ):
        try:
            dt = datetime.strptime(s, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TOKYO)
            return dt
        except ValueError:
            continue
    return None


def _parse_reasons(s: str) -> list[str]:
    """Parse reasons=['a','b'] or reasons=[] into list of strings."""
    if not s or s == "[]":
        return []
    # Match [...]
    m = re.search(r"\[(.*)\]", s)
    if not m:
        return []
    inner = m.group(1).strip()
    if not inner:
        return []
    # Split by ',' but respect quoted strings
    parts = re.findall(r"'([^']*)'", inner)
    return [p.strip() for p in parts if p.strip()]


def parse_market_log_line(line: str) -> Optional[MarketFeatureData]:
    """
    Parse a single log line. Only [H1] lines are parsed; [M30] etc return None.
    Format: [H1] key1=value1 key2=value2 ... reasons=['a','b']
    """
    if not line or not line.strip():
        return None
    line = line.strip()
    if not line.startswith("[H1]"):
        return None
    rest = line[4:].strip()
    # Extract reasons= [...] first (value may contain spaces and commas)
    raw = {}
    reasons_match = re.search(r"reasons=(\[.*\])\s*$", rest)
    if reasons_match:
        raw["reasons"] = _parse_reasons(reasons_match.group(1))
        rest = rest[: reasons_match.start()].strip()
    # Parse key=value; value can be non-space or "date time+tz" until next key=
    pattern = r"(\w+)=(\[.*?\]|[^\s=]+(?:\s+[^\s=]+)*?)(?=\s+\w+=|\s*$)"
    for m in re.finditer(pattern, rest):
        k, v = m.group(1), m.group(2).strip()
        if k == "reasons" and k in raw:
            continue
        raw[k] = v
    if "reasons" not in raw:
        raw["reasons"] = []
    for k, v in list(raw.items()):
        if k == "reasons":
            if isinstance(v, list):
                continue
            raw[k] = _parse_reasons(str(v))
            continue
        if k in (
            "open",
            "high",
            "low",
            "close",
            "volume",
            "taker_buy_share",
            "taker_buy_ratio",
            "openInterest",
            "oi_d",
            "oi_d_z",
            "longShortRatio",
            "lsr_log_z",
            "atrp14",
            "adx14",
            "rsi14",
            "dir_score",
            "dir_conf",
        ):
            try:
                raw[k] = float(v.replace("+", "").replace(",", ""))
            except (ValueError, TypeError):
                raw[k] = 0.0
        if k in ("tag_ls_extreme_long", "tag_ls_extreme_short"):
            try:
                raw[k] = int(float(v))
            except (ValueError, TypeError):
                raw[k] = 0
    # Map API keys to model fields
    bar_ts = _parse_datetime(str(raw.get("bar_ts", "")))
    tokyo_now = _parse_datetime(str(raw.get("tokyo_now", "")))
    return MarketFeatureData(
        timeframe="H1",
        tokyo_now=tokyo_now,
        symbol=str(raw.get("symbol", "")),
        bar_ts=bar_ts,
        open=safe_float(raw.get("open")),
        high=safe_float(raw.get("high")),
        low=safe_float(raw.get("low")),
        close=safe_float(raw.get("close")),
        volume=safe_float(raw.get("volume")),
        taker_buy_share=raw.get("taker_buy_share") if isinstance(raw.get("taker_buy_share"), (int, float)) else None,
        taker_buy_ratio=raw.get("taker_buy_ratio") if isinstance(raw.get("taker_buy_ratio"), (int, float)) else None,
        open_interest=raw.get("openInterest") if isinstance(raw.get("openInterest"), (int, float)) else None,
        oi_d=raw.get("oi_d") if isinstance(raw.get("oi_d"), (int, float)) else None,
        oi_d_z=raw.get("oi_d_z") if isinstance(raw.get("oi_d_z"), (int, float)) else None,
        oi_driver=str(raw["oi_driver"]) if raw.get("oi_driver") else None,
        long_short_ratio=raw.get("longShortRatio") if isinstance(raw.get("longShortRatio"), (int, float)) else None,
        lsr_log_z=raw.get("lsr_log_z") if isinstance(raw.get("lsr_log_z"), (int, float)) else None,
        tag_ls_extreme_long=raw.get("tag_ls_extreme_long"),
        tag_ls_extreme_short=raw.get("tag_ls_extreme_short"),
        atrp14=raw.get("atrp14") if isinstance(raw.get("atrp14"), (int, float)) else None,
        adx14=raw.get("adx14") if isinstance(raw.get("adx14"), (int, float)) else None,
        rsi14=raw.get("rsi14") if isinstance(raw.get("rsi14"), (int, float)) else None,
        dir_score=raw.get("dir_score") if isinstance(raw.get("dir_score"), (int, float)) else None,
        dir_conf=raw.get("dir_conf") if isinstance(raw.get("dir_conf"), (int, float)) else None,
        reasons=raw.get("reasons") if isinstance(raw.get("reasons"), list) else _parse_reasons(str(raw.get("reasons", "[]"))),
    )


def parse_market_log_response(lines: list[str]) -> list[MarketFeatureData]:
    """Parse all lines and return list of H1 MarketFeatureData (order preserved)."""
    result: list[MarketFeatureData] = []
    for line in lines:
        rec = parse_market_log_line(line)
        if rec is not None:
            result.append(rec)
    return result


def find_h1_bar_for_window(
    records: list[MarketFeatureData],
    start_time: datetime,
    end_time: datetime,
    tolerance_seconds: int = 3600,
) -> Optional[MarketFeatureData]:
    """
    Find H1 bar for the window. Prefer exact bar_ts == start_time;
    else closest bar to start_time within tolerance_seconds.
    """
    if not records:
        return None
    for r in records:
        if r.bar_ts is None:
            continue
        if r.bar_ts.tzinfo is None:
            r.bar_ts = r.bar_ts.replace(tzinfo=TOKYO)
        if start_time.tzinfo is None:
            start_time = start_time.replace(tzinfo=TOKYO)
        if r.bar_ts == start_time:
            return r
    # Closest by abs difference
    best: Optional[MarketFeatureData] = None
    best_diff_sec = float("inf")
    for r in records:
        if r.bar_ts is None:
            continue
        if r.bar_ts.tzinfo is None:
            r.bar_ts = r.bar_ts.replace(tzinfo=TOKYO)
        diff = abs((r.bar_ts - start_time).total_seconds())
        if diff <= tolerance_seconds and diff < best_diff_sec:
            best_diff_sec = diff
            best = r
    return best
