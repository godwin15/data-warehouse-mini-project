import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.schemas.requests import QuestionRequest
from app.services.rag import ask_question
from app.services.health import check_health

from app.jobs.job_manager import (
    execute_embedding_job,
    get_job_status,
    JobAlreadyRunningError
)

from app.jobs.scheduler import (
    start_scheduler,
    stop_scheduler,
    get_scheduler_status
)


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting RAG application.")

    start_scheduler()

    try:
        yield

    finally:
        stop_scheduler()
        logger.info("RAG application stopped.")


app = FastAPI(
    title="Data Warehouse RAG API",
    description=(
        "A Retrieval-Augmented Generation system "
        "for structured warehouse analytics."
    ),
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():

    return {
        "application": "Data Warehouse RAG API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health():

    result = check_health()

    return JSONResponse(
        status_code=(
            200 if result["status"] == "healthy"
            else 503
        ),
        content=result
    )


@app.post("/ask")
def ask(request: QuestionRequest):

    try:
        return ask_question(request.question)

    except Exception:
        logger.exception("Question processing failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the question."
        )


@app.post("/embed")
def embed():

    try:
        return execute_embedding_job(
            trigger="manual"
        )

    except JobAlreadyRunningError:
        raise HTTPException(
            status_code=409,
            detail="An embedding job is already running."
        )

    except Exception:
        logger.exception("Embedding job failed.")

        raise HTTPException(
            status_code=500,
            detail="Embedding job failed."
        )


@app.get("/embedding/status")
def embedding_status():

    return {
        "scheduler": get_scheduler_status(),
        "job": get_job_status()
    }