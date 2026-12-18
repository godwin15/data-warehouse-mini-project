import httpx

from app.core.config import settings


def generate_embedding(
    text: str,
    is_query: bool = False
) -> list[float]:

    if not text.strip():
        raise ValueError("Embedding input cannot be empty.")

    prefix = (
        "search_query: "
        if is_query
        else "search_document: "
    )

    response = httpx.post(
        f"{settings.OLLAMA_BASE_URL}/api/embed",
        json={
            "model": settings.EMBEDDING_MODEL,
            "input": prefix + text
        },
        timeout=120.0
    )

    response.raise_for_status()

    embedding = response.json()["embeddings"][0]

    if len(embedding) != settings.EMBEDDING_DIMENSION:
        raise ValueError(
            f"Unexpected embedding dimension: "
            f"{len(embedding)}"
        )

    return embedding
