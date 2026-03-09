"""Tests for image service."""
import tempfile
from pathlib import Path

import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

from app.services.image_service import ImageService
from app.models.summary_models import HourlySummary
from app.models.tweet_models import LLMAnalysisResult

TOKYO = ZoneInfo("Asia/Tokyo")


@pytest.fixture
def sample_summary():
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
        orderbook_bias_label="bid-side bias",
        lvl_sup_wall=72400,
        lvl_res_wall=73500,
        one_line_data_summary="Price +1.53%; OI up buy-driven",
    )


@pytest.fixture
def sample_analysis():
    return LLMAnalysisResult(
        short_analysis="Hourly close higher, buy-side firm.",
        tweet_text="BTC hourly update...",
        image_title="BTC Hourly: Buy-side firm",
        image_bullets=["Price +1.5%", "OB bid bias", "Resistance 73.5k"],
        sentiment="bullish",
        hashtags=["#BTC", "#Crypto"],
    )


def test_generate_creates_png_file(sample_summary, sample_analysis):
    with tempfile.TemporaryDirectory() as tmp:
        svc = ImageService(output_dir=tmp)
        path = svc.generate(sample_summary, sample_analysis)
        assert path.exists()
        assert path.suffix == ".png"
        assert path.stat().st_size > 0
        # 1600x900
        from PIL import Image
        img = Image.open(path)
        assert img.size == (1600, 900)
