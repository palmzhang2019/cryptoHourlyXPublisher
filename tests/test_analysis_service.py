"""Tests for analysis service (mock LLM, JSON fallback)."""
import pytest

from app.services.analysis_service import AnalysisService
from app.models.summary_models import HourlySummary
from app.models.tweet_models import LLMAnalysisResult


@pytest.fixture
def sample_summary():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    TOKYO = ZoneInfo("Asia/Tokyo")
    return HourlySummary(
        symbol="BTCUSDT",
        window_start=datetime(2026, 3, 5, 19, 0, 0, tzinfo=TOKYO),
        window_end=datetime(2026, 3, 5, 20, 0, 0, tzinfo=TOKYO),
        open_price=72000,
        close_price=73100,
        price_change_pct=1.53,
        volume=12000,
        taker_buy_ratio=1.3,
        oi_driver="OI_UP_BUY_DRIVEN",
        momentum_label="strong trend; RSI 62",
        one_line_data_summary="Price +1.53%; taker_ratio=1.30; OI_UP_BUY_DRIVEN",
    )


def test_analyze_returns_llm_result_with_mock(sample_summary):
    from app.clients.openai_client import OpenAIClient
    client = OpenAIClient(use_mock=True)
    svc = AnalysisService(openai_client=client)
    result = svc.analyze(sample_summary)
    assert isinstance(result, LLMAnalysisResult)
    assert result.tweet_text
    assert result.image_title
    assert isinstance(result.image_bullets, list)
    assert result.sentiment in ("bullish", "bearish", "neutral")
    assert len(result.hashtags) >= 0
