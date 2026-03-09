"""Central configuration from environment variables."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# OpenAI
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Market API (API A)
MARKET_API_BASE_URL: str = os.getenv("MARKET_API_BASE_URL", "http://161.33.186.10:8000")
MARKET_API_FILE_SUFFIX: str = os.getenv("MARKET_API_FILE_SUFFIX", ".log")
MARKET_API_FETCH_N: int = int(os.getenv("MARKET_API_FETCH_N", "200"))

# Orderbook API (API B)
ORDERBOOK_API_BASE_URL: str = os.getenv(
    "ORDERBOOK_API_BASE_URL", "http://101.55.67.101:8001"
)
ORDERBOOK_DEFAULT_WINDOW: str = os.getenv("ORDERBOOK_DEFAULT_WINDOW", "1h")
ORDERBOOK_API_FETCH_N: int = int(os.getenv("ORDERBOOK_API_FETCH_N", "10"))

# X (Twitter) API
X_API_KEY: str = os.getenv("X_API_KEY", "")
X_API_SECRET: str = os.getenv("X_API_SECRET", "")
X_ACCESS_TOKEN: str = os.getenv("X_ACCESS_TOKEN", "")
X_ACCESS_TOKEN_SECRET: str = os.getenv("X_ACCESS_TOKEN_SECRET", "")
X_BEARER_TOKEN: str = os.getenv("X_BEARER_TOKEN", "")

# Symbols
SYMBOLS_STR: str = os.getenv("SYMBOLS", "BTCUSDT,ETHUSDT,SOLUSDT")
SYMBOLS: list[str] = [s.strip() for s in SYMBOLS_STR.split(",") if s.strip()]

# Schedule
POST_MINUTE_OFFSET: int = int(os.getenv("POST_MINUTE_OFFSET", "3"))

# Output and logs
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "./output")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# Language and mode
DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "en")
DRY_RUN: bool = os.getenv("DRY_RUN", "true").lower() in ("true", "1", "yes")
USE_MOCK_DATA: bool = os.getenv("USE_MOCK_DATA", "true").lower() in (
    "true",
    "1",
    "yes",
)

# Bar alignment: max allowed seconds difference for "closest" bar
BAR_TS_TOLERANCE_SECONDS: int = int(os.getenv("BAR_TS_TOLERANCE_SECONDS", "3600"))


def ensure_output_dir() -> Path:
    """Create OUTPUT_DIR if it does not exist."""
    p = Path(OUTPUT_DIR)
    p.mkdir(parents=True, exist_ok=True)
    return p
