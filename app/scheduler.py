"""APScheduler: run pipeline at POST_MINUTE_OFFSET minutes past every hour."""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import POST_MINUTE_OFFSET
from app.logger import get_logger
from app.services.pipeline_service import PipelineService

logger = get_logger(__name__)


def _job() -> None:
    """Hourly job: run pipeline."""
    logger.info("Scheduled hourly job started")
    try:
        PipelineService().run_hourly_pipeline()
    except Exception as e:
        logger.exception("Hourly job failed: {}", e)
    logger.info("Scheduled hourly job finished")


def start_scheduler() -> BlockingScheduler:
    """Start blocking scheduler: run at minute POST_MINUTE_OFFSET every hour."""
    scheduler = BlockingScheduler()
    scheduler.add_job(
        _job,
        CronTrigger(minute=POST_MINUTE_OFFSET, hour="*"),
        id="hourly_pipeline",
    )
    logger.info("Scheduler: run at {} minutes past every hour", POST_MINUTE_OFFSET)
    scheduler.start()
    return scheduler
