"""Hourly pipeline: for each symbol, fetch -> align -> summary -> analysis -> image -> publish -> store."""
from pathlib import Path

from app.config import (
    SYMBOLS,
    OUTPUT_DIR,
    USE_MOCK_DATA,
    ensure_output_dir,
)
from app.logger import get_logger
from app.storage.posted_store import PostedStore
from app.utils.time_utils import get_window_start_end, get_tokyo_now, format_bar_ts
from app.services.fetch_service import FetchService
from app.services.summary_service import SummaryService
from app.services.analysis_service import AnalysisService
from app.services.image_service import ImageService
from app.services.publish_service import PublishService

logger = get_logger(__name__)


class PipelineService:
    """Run hourly pipeline for all symbols; single symbol failure does not stop others."""

    def __init__(
        self,
        fetch_service: FetchService | None = None,
        summary_service: SummaryService | None = None,
        analysis_service: AnalysisService | None = None,
        image_service: ImageService | None = None,
        publish_service: PublishService | None = None,
        posted_store: PostedStore | None = None,
    ):
        self.fetch_service = fetch_service or FetchService()
        self.summary_service = summary_service or SummaryService()
        self.analysis_service = analysis_service or AnalysisService()
        self.image_service = image_service or ImageService()
        self.publish_service = publish_service or PublishService()
        ensure_output_dir()
        self.posted_store = posted_store or PostedStore(OUTPUT_DIR)

    def run_hourly_pipeline(self) -> None:
        """Compute window, then process each symbol. Skip if already posted."""
        start_time, end_time = get_window_start_end()
        window_start_iso = format_bar_ts(start_time)
        window_end_iso = format_bar_ts(end_time)
        logger.info("Run hourly pipeline window {} -> {}", window_start_iso, window_end_iso)

        for symbol in SYMBOLS:
            try:
                self._process_symbol(symbol, start_time, end_time, window_start_iso, window_end_iso)
            except Exception as e:
                logger.exception("Pipeline failed for symbol {}: {}", symbol, e)

    def _process_symbol(
        self,
        symbol: str,
        start_time,
        end_time,
        window_start_iso: str,
        window_end_iso: str,
    ) -> None:
        """Fetch, align, summary, analyze, image, publish, store for one symbol."""
        if self.posted_store.is_posted(symbol, window_start_iso, window_end_iso):
            logger.info("Already posted for {} {}–{}; skip", symbol, window_start_iso, window_end_iso)
            return

        market_lines = self.fetch_service.fetch_market_lines(symbol)
        if not market_lines:
            logger.warning("No market lines for {}; skip", symbol)
            return

        orderbook_list = self.fetch_service.fetch_orderbook(symbol)
        if not orderbook_list:
            logger.warning("No orderbook data for {}; continue with market-only summary", symbol)

        summary = self.summary_service.build_summary(
            market_lines,
            orderbook_list,
            symbol,
            start_time,
            end_time,
        )
        if summary is None:
            logger.warning("No summary for {}; skip", symbol)
            return

        analysis = self.analysis_service.analyze(summary)
        image_path = self.image_service.generate(summary, analysis)
        result = self.publish_service.publish(
            tweet_text=analysis.tweet_text,
            image_path=image_path,
            analysis=analysis,
        )
        if not result.success:
            logger.error("Publish failed for {}: {}", symbol, result.error_message)
            return

        posted_at = get_tokyo_now().isoformat()
        self.posted_store.mark_posted(
            symbol,
            window_start_iso,
            window_end_iso,
            posted_at=posted_at,
            tweet_id=result.tweet_id or "",
        )
        logger.info("Published {} tweet_id={}", symbol, result.tweet_id)
