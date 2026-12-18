from app.services.embeddings import generate_embedding
from app.services.vector_store import search_documents


def retrieve_documents(
    question: str,
    limit: int = 5,
    filters: dict | None = None
) -> list[dict]:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    query_vector = generate_embedding(
        question,
        is_query=True
    )

    documents = search_documents(
        query_vector=query_vector,
        limit=limit,
        filters=filters
    )

    return documents