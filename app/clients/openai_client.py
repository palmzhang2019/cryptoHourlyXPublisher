"""OpenAI client for tweet analysis. Supports mock mode."""
import json
import re
from typing import Optional

from app.config import OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK_DATA
from app.logger import get_logger
from app.models.tweet_models import LLMAnalysisResult
from app.utils.retry_utils import with_retry
from app.utils.text_utils import extract_json_block

logger = get_logger(__name__)

# Mock response when USE_MOCK_DATA is True
MOCK_ANALYSIS = LLMAnalysisResult(
    short_analysis="Hourly close higher with buy-side activity firm; OI and order book supportive.",
    tweet_text="""BTCUSDT hourly update:

BTC closed the last hour higher with buy-side activity still firm, while order-book imbalance remained mildly supportive. OI behavior and wall structure suggest follow-through is possible, but resistance overhead still matters.

Watch short-term liquidity shifts near key levels.

#BTC #Bitcoin #Crypto""",
    image_title="BTC Hourly: Buy-side firm, OB supportive",
    image_bullets=[
        "Price +0.2% vs prior hour",
        "Taker buy ratio 1.31, OI up buy-driven",
        "OB imbalance mildly bid-side",
        "Resistance near 73.5k",
    ],
    sentiment="bullish",
    hashtags=["#BTC", "#Bitcoin", "#Crypto"],
)


def _parse_response(text: str) -> Optional[LLMAnalysisResult]:
    """Parse JSON from model response; try raw parse then extract block."""
    text = (text or "").strip()
    # Try full content as JSON
    try:
        data = json.loads(text)
        return LLMAnalysisResult.model_validate(data)
    except Exception:
        pass
    # Try to extract {...} block
    block = extract_json_block(text)
    if block:
        try:
            data = json.loads(block)
            return LLMAnalysisResult.model_validate(data)
        except Exception:
            pass
    # Code block
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if m:
        try:
            data = json.loads(m.group(1).strip())
            return LLMAnalysisResult.model_validate(data)
        except Exception:
            pass
    return None


class OpenAIClient:
    """Call ChatGPT for analysis; returns LLMAnalysisResult. Mock when USE_MOCK_DATA."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        use_mock: bool | None = None,
    ):
        self.api_key = api_key or OPENAI_API_KEY
        self.model = model or OPENAI_MODEL
        self.use_mock = use_mock if use_mock is not None else USE_MOCK_DATA

    def analyze(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> LLMAnalysisResult:
        """Return structured analysis; in mock mode return MOCK_ANALYSIS."""
        if self.use_mock:
            logger.info("OpenAI mock: returning fixed LLMAnalysisResult")
            return MOCK_ANALYSIS
        return self._call_api(system_prompt, user_prompt)

    @with_retry(max_attempts=3)
    def _call_api(self, system_prompt: str, user_prompt: str) -> LLMAnalysisResult:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        resp = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        text = resp.choices[0].message.content if resp.choices else ""
        parsed = _parse_response(text)
        if parsed is not None:
            return parsed
        logger.warning("OpenAI response was not valid JSON; using fallback tweet")
        return LLMAnalysisResult(
            short_analysis="Analysis unavailable.",
            tweet_text=f"Hourly market update. Data summary: {user_prompt[:200]}... #Crypto",
            image_title="Hourly Update",
            image_bullets=["See tweet for details."],
            sentiment="neutral",
            hashtags=["#Crypto"],
        )
