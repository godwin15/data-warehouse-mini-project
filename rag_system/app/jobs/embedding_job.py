import logging
from time import perf_counter

from app.services.warehouse import get_weather_records
from app.services.transformer import transform_weather_record
from app.services.embeddings import generate_embedding
from app.services.vector_store import (
    create_collection,
    upsert_documents,
    count_documents
)


logger = logging.getLogger(__name__)


def run_embedding_job() -> dict:
    start_time = perf_counter()

    logger.info("Starting embedding job.")

    create_collection()

    records = get_weather_records()

    documents = []

    for record in records:
        document = transform_weather_record(record)

        document["embedding"] = generate_embedding(
            document["text"]
        )

        documents.append(document)

        logger.info(
            "Generated embedding for record %s",
            document["id"]
        )

    if documents:
        upsert_documents(documents)

    result = {
        "status": "success",
        "records_processed": len(records),
        "documents_indexed": len(documents),
        "total_documents": count_documents(),
        "duration_seconds": round(
            perf_counter() - start_time, 2
        )
    }

    logger.info("Embedding job completed: %s", result)

    return result
