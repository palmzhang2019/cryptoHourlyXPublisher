"""Tests for posted store."""
import json
import tempfile
from pathlib import Path

import pytest

from app.storage.posted_store import PostedStore


def test_is_posted_returns_false_initially():
    with tempfile.TemporaryDirectory() as tmp:
        store = PostedStore(base_dir=tmp)
        assert store.is_posted("BTCUSDT", "2026-03-09T13:00:00+09:00", "2026-03-09T14:00:00+09:00") is False


def test_mark_posted_then_is_posted():
    with tempfile.TemporaryDirectory() as tmp:
        store = PostedStore(base_dir=tmp)
        store.mark_posted(
            "BTCUSDT",
            "2026-03-09T13:00:00+09:00",
            "2026-03-09T14:00:00+09:00",
            posted_at="2026-03-09T14:03:11+09:00",
            tweet_id="123456",
        )
        assert store.is_posted("BTCUSDT", "2026-03-09T13:00:00+09:00", "2026-03-09T14:00:00+09:00") is True
        path = Path(tmp) / "posted_store.json"
        assert path.exists()
        data = json.loads(path.read_text())
        key = "BTCUSDT_2026-03-09T13:00:00+09:00_2026-03-09T14:00:00+09:00"
        assert key in data
        assert data[key]["tweet_id"] == "123456"
