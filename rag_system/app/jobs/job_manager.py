from copy import deepcopy
from datetime import datetime, timezone
from threading import Lock

from app.jobs.embedding_job import run_embedding_job


execution_lock = Lock()
status_lock = Lock()


job_status = {
    "status": "idle",
    "is_running": False,
    "last_trigger": None,
    "last_started_at": None,
    "last_finished_at": None,
    "last_success_at": None,
    "last_result": None,
    "last_error": None
}


class JobAlreadyRunningError(Exception):
    pass


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_job_status() -> dict:

    with status_lock:
        return deepcopy(job_status)


def execute_embedding_job(
    trigger: str = "manual"
) -> dict:

    if not execution_lock.acquire(blocking=False):
        raise JobAlreadyRunningError(
            "An embedding job is already running."
        )

    try:

        with status_lock:
            job_status.update({
                "status": "running",
                "is_running": True,
                "last_trigger": trigger,
                "last_started_at": current_timestamp(),
                "last_finished_at": None,
                "last_error": None
            })

        result = run_embedding_job()

        with status_lock:
            job_status.update({
                "status": "success",
                "last_success_at": current_timestamp(),
                "last_result": result
            })

        return result

    except Exception as error:

        with status_lock:
            job_status.update({
                "status": "failed",
                "last_error": type(error).__name__
            })

        raise

    finally:

        with status_lock:
            job_status.update({
                "is_running": False,
                "last_finished_at": current_timestamp()
            })

        execution_lock.release()