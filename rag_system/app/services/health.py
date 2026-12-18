import httpx

from sqlalchemy import text

from app.core.config import settings
from app.services.warehouse import engine
from app.services.vector_store import client


def check_health() -> dict:

    services = {}

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        services["postgres"] = "healthy"

    except Exception:
        services["postgres"] = "unavailable"

    try:
        client.get_collections()

        services["qdrant"] = "healthy"

    except Exception:
        services["qdrant"] = "unavailable"

    try:
        response = httpx.get(
            f"{settings.OLLAMA_BASE_URL}/api/tags",
            timeout=10
        )

        response.raise_for_status()

        models = {
            model["name"]
            for model in response.json()["models"]
        }

        services["ollama"] = "healthy"

        services["llm_model"] = (
            "healthy"
            if settings.LLM_MODEL in models
            else "unavailable"
        )

        services["embedding_model"] = (
            "healthy"
            if (
                settings.EMBEDDING_MODEL in models
                or f"{settings.EMBEDDING_MODEL}:latest" in models
            )
            else "unavailable"
        )

    except Exception:
        services["ollama"] = "unavailable"
        services["llm_model"] = "unknown"
        services["embedding_model"] = "unknown"

    return {
        "status": (
            "healthy"
            if all(
                status == "healthy"
                for status in services.values()
            )
            else "degraded"
        ),
        "services": services
    }