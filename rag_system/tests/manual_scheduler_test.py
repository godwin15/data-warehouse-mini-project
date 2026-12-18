import json
import logging
import time

from datetime import datetime, timedelta, timezone

from app.jobs.scheduler import (
    scheduler,
    start_scheduler,
    stop_scheduler,
    scheduled_embedding_job
)

from app.jobs.job_manager import get_job_status


logging.basicConfig(level=logging.INFO)


def test_scheduled_execution():

    start_scheduler()

    try:

        scheduler.add_job(
            func=scheduled_embedding_job,
            trigger="date",
            run_date=(
                datetime.now(timezone.utc)
                + timedelta(seconds=5)
            ),
            id="temporary_scheduler_test",
            replace_existing=True
        )

        print("Waiting for automatic execution...")

        deadline = time.monotonic() + 180

        while time.monotonic() < deadline:

            status = get_job_status()

            if (
                status["last_trigger"] == "scheduled"
                and not status["is_running"]
                and status["status"] in ("success", "failed")
            ):
                break

            time.sleep(1)

        status = get_job_status()

        print("\nFINAL JOB STATUS:")
        print(json.dumps(status, indent=4))

        assert status["status"] == "success"
        assert status["last_trigger"] == "scheduled"
        assert status["is_running"] is False
        assert status["last_result"]["total_documents"] == 8

        print("\nAUTOMATIC SCHEDULER TEST PASSED.")

    finally:
        stop_scheduler()


if __name__ == "__main__":
    test_scheduled_execution()