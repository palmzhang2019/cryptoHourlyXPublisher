"""X (Twitter) API client: upload media and post tweet. Supports dry_run."""
from pathlib import Path
from typing import Optional

import tweepy

from app.config import (
    X_API_KEY,
    X_API_SECRET,
    X_ACCESS_TOKEN,
    X_ACCESS_TOKEN_SECRET,
    X_BEARER_TOKEN,
    DRY_RUN,
)
from app.logger import get_logger

logger = get_logger(__name__)


class XClient:
    """Upload image and post tweet. When DRY_RUN=True, only log and return fake tweet_id."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        access_token: str | None = None,
        access_token_secret: str | None = None,
        bearer_token: str | None = None,
        dry_run: bool | None = None,
    ):
        self.api_key = api_key or X_API_KEY
        self.api_secret = api_secret or X_API_SECRET
        self.access_token = access_token or X_ACCESS_TOKEN
        self.access_token_secret = access_token_secret or X_ACCESS_TOKEN_SECRET
        self.bearer_token = bearer_token or X_BEARER_TOKEN
        self.dry_run = dry_run if dry_run is not None else DRY_RUN

    def _client(self) -> tweepy.Client | None:
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            return None
        return tweepy.Client(
            consumer_key=self.api_key,
            consumer_secret=self.api_secret,
            access_token=self.access_token,
            access_token_secret=self.access_token_secret,
        )

    def upload_media(self, image_path: str | Path) -> Optional[str]:
        """Upload image and return media_id. In dry_run return 'dry_run_media_id'."""
        if self.dry_run:
            logger.info("X dry_run: skip upload, return fake media_id")
            return "dry_run_media_id"
        client = self._client()
        if not client:
            logger.warning("X credentials missing; cannot upload")
            return None
        api = tweepy.API(
            tweepy.OAuth1UserHandler(
                self.api_key,
                self.api_secret,
                self.access_token,
                self.access_token_secret,
            )
        )
        path = Path(image_path)
        if not path.is_file():
            logger.error("Image file not found: {}", path)
            return None
        try:
            media = api.media_upload(filename=str(path))
            return str(media.media_id)
        except Exception as e:
            logger.exception("X media upload failed: {}", e)
            return None

    def create_tweet(
        self,
        text: str,
        media_ids: list[str] | None = None,
    ) -> Optional[str]:
        """Post tweet with optional media. Return tweet_id or None. In dry_run return 'dry_run_tweet_id'."""
        if self.dry_run:
            logger.info("X dry_run: skip post, return fake tweet_id. Text length={}", len(text))
            return "dry_run_tweet_id"
        client = self._client()
        if not client:
            logger.warning("X credentials missing; cannot post")
            return None
        try:
            kwargs: dict = {"text": text}
            if media_ids:
                kwargs["media_ids"] = media_ids
            resp = client.create_tweet(**kwargs)
            if resp and resp.data and resp.data.get("id"):
                return str(resp.data["id"])
            return None
        except Exception as e:
            logger.exception("X create_tweet failed: {}", e)
            return None
