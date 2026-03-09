"""LLM analysis result and publish result."""
from typing import Optional

from pydantic import BaseModel, Field


class LLMAnalysisResult(BaseModel):
    """Structured output from ChatGPT for tweet and image."""

    short_analysis: str = ""
    tweet_text: str = ""
    image_title: str = ""
    image_bullets: list[str] = Field(default_factory=list)
    sentiment: str = "neutral"
    hashtags: list[str] = Field(default_factory=list)


class PublishResult(BaseModel):
    """Result of publishing to X."""

    success: bool = False
    tweet_id: Optional[str] = None
    error_message: Optional[str] = None
