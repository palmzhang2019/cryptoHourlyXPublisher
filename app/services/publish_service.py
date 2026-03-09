"""Upload image and post tweet via XClient; return PublishResult."""
from pathlib import Path
from typing import Optional

from app.clients.x_client import XClient
from app.logger import get_logger
from app.models.tweet_models import LLMAnalysisResult, PublishResult
from app.utils.time_utils import get_tokyo_now

logger = get_logger(__name__)


class PublishService:
    """Publish tweet with image to X."""

    def __init__(self, x_client: XClient | None = None):
        self.x_client = x_client or XClient()

    def publish(
        self,
        tweet_text: str,
        image_path: str | Path,
        analysis: Optional[LLMAnalysisResult] = None,
    ) -> PublishResult:
        """Upload image, then create tweet with text and media. Return PublishResult."""
        image_path = Path(image_path)
        if not image_path.is_file():
            logger.error("Image not found: {}", image_path)
            return PublishResult(success=False, error_message=f"Image not found: {image_path}")
        media_id = self.x_client.upload_media(image_path)
        if not media_id:
            return PublishResult(success=False, error_message="Media upload failed")
        tweet_id = self.x_client.create_tweet(tweet_text, media_ids=[media_id])
        if tweet_id:
            return PublishResult(success=True, tweet_id=tweet_id)
        return PublishResult(success=False, error_message="Create tweet failed")
