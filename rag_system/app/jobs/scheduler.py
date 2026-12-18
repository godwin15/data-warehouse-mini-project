import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.jobs.job_manager import (
    execute_embedding_job,
    JobAlreadyRunningError
)


logger = logging.getLogger(__name__)


scheduler = BackgroundScheduler(
    timezone=settings.SCHEDULER_TIMEZONE
)


def scheduled_embedding_job() -> None:

    logger.info("Scheduled embedding job triggered.")

    try:
        result = execute_embedding_job(
            trigger="scheduled"
        )

        logger.info(
            "Scheduled embedding job completed: %s",
            result
        )

    except JobAlreadyRunningError:
        logger.warning(
            "Scheduled execution skipped because "
            "another embedding job is running."
        )

    except Exception:
        logger.exception(
            "Scheduled embedding job failed."
        )
        raise


def start_scheduler() -> None:

    if not settings.SCHEDULER_ENABLED:
        logger.info("Scheduler is disabled.")
        return

    if scheduler.running:
        return

    scheduler.add_job(
        func=scheduled_embedding_job,
        trigger=CronTrigger(
            hour=settings.EMBEDDING_SCHEDULE_HOURS,
            minute=0,
            timezone=settings.SCHEDULER_TIMEZONE
        ),
        id="warehouse_embedding_job",
        name="Warehouse Embedding Job",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600
    )

    scheduler.start()

    logger.info("Embedding scheduler started.")

    job = scheduler.get_job(
        "warehouse_embedding_job"
    )

    logger.info(
        "Next scheduled execution: %s",
        job.next_run_time
    )


def stop_scheduler() -> None:

    if scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("Embedding scheduler stopped.")


def get_scheduler_status() -> dict:

    job = scheduler.get_job(
        "warehouse_embedding_job"
    )

    next_run = (
        getattr(job, "next_run_time", None)
        if job else None
    )

    return {
        "enabled": settings.SCHEDULER_ENABLED,
        "running": scheduler.running,
        "timezone": settings.SCHEDULER_TIMEZONE,
        "schedule_hours": settings.EMBEDDING_SCHEDULE_HOURS,
        "next_run_at": (
            next_run.isoformat()
            if next_run else None
        )
    }