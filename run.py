"""
Entry point: load env, setup logger, then either run scheduler or one-shot pipeline.
Run one-shot pipeline when USE_MOCK_DATA=true so we can test full flow without waiting for cron.
"""
import os

from dotenv import load_dotenv

load_dotenv()

from app.logger import setup_logger, get_logger
from app.services.pipeline_service import PipelineService

logger = get_logger(__name__)


def run_once() -> None:
    """Run hourly pipeline once (for testing or manual trigger)."""
    setup_logger()
    logger.info("Run pipeline once (one-shot)")
    PipelineService().run_hourly_pipeline()
    logger.info("Pipeline run finished")


def run_scheduler() -> None:
    """Run blocking scheduler (hourly at POST_MINUTE_OFFSET)."""
    from app.main import main
    main()


if __name__ == "__main__":
    # Default: one-shot so that `python run.py` runs full mock flow; set RUN_SCHEDULER=1 for cron
    if os.getenv("RUN_SCHEDULER", "").lower() in ("1", "true", "yes"):
        run_scheduler()
    else:
        run_once()
