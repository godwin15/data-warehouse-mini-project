from threading import Event, Thread
from unittest.mock import patch

import pytest

from app.jobs.job_manager import (
    execute_embedding_job,
    get_job_status,
    JobAlreadyRunningError
)


def test_concurrent_execution_is_blocked():

    job_started = Event()
    release_job = Event()
    errors = []

    def simulated_embedding_job():

        job_started.set()

        if not release_job.wait(timeout=10):
            raise TimeoutError("Test job timed out.")

        return {
            "status": "success",
            "records_processed": 8,
            "documents_indexed": 8,
            "total_documents": 8,
            "duration_seconds": 0
        }

    def background_job():

        try:
            execute_embedding_job(
                trigger="scheduled"
            )
        except Exception as error:
            errors.append(error)

    with patch(
        "app.jobs.job_manager.run_embedding_job",
        side_effect=simulated_embedding_job
    ):

        thread = Thread(target=background_job)
        thread.start()

        try:

            assert job_started.wait(timeout=5)

            assert get_job_status()["is_running"] is True

            with pytest.raises(JobAlreadyRunningError):

                execute_embedding_job(
                    trigger="manual"
                )

        finally:

            release_job.set()
            thread.join(timeout=10)

        assert not thread.is_alive()
        assert not errors
        assert get_job_status()["is_running"] is False
        assert get_job_status()["status"] == "success"