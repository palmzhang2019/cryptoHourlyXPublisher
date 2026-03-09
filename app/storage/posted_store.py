"""Local JSON store for posted tweets: prevent duplicate posts per symbol+window."""
import json
from pathlib import Path
from typing import Optional

from app.logger import get_logger
from app.utils.time_utils import format_bar_ts

logger = get_logger(__name__)


def _store_path(base_dir: str | Path) -> Path:
    return Path(base_dir) / "posted_store.json"


def _make_key(symbol: str, window_start_iso: str, window_end_iso: str) -> str:
    return f"{symbol}_{window_start_iso}_{window_end_iso}"


class PostedStore:
    """Persist posted_at and tweet_id by symbol and window. Key format: {symbol}_{window_start}_{window_end}."""

    def __init__(self, base_dir: str | Path = "./output"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._path = _store_path(self.base_dir)
        self._data: dict = {}
        self._load()

    def _load(self) -> None:
        if self._path.is_file():
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except Exception as e:
                logger.warning("PostedStore load failed: {}", e)
                self._data = {}

    def _save(self) -> None:
        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.exception("PostedStore save failed: {}", e)

    def is_posted(self, symbol: str, window_start_iso: str, window_end_iso: str) -> bool:
        """Return True if this symbol+window was already posted."""
        key = _make_key(symbol, window_start_iso, window_end_iso)
        return key in self._data

    def mark_posted(
        self,
        symbol: str,
        window_start_iso: str,
        window_end_iso: str,
        posted_at: str,
        tweet_id: str,
    ) -> None:
        """Record a successful post."""
        key = _make_key(symbol, window_start_iso, window_end_iso)
        self._data[key] = {
            "posted_at": posted_at,
            "tweet_id": tweet_id,
        }
        self._save()
        logger.info("PostedStore: marked posted {}", key)
