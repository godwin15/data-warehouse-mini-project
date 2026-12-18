from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue
)

from app.core.config import settings


client = QdrantClient(
    url=settings.QDRANT_URL,
    timeout=60
)


def create_collection() -> None:
    if not client.collection_exists(
        settings.QDRANT_COLLECTION
    ):
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=settings.EMBEDDING_DIMENSION,
                distance=Distance.COSINE
            )
        )

        print("Collection created successfully.")
    else:
        print("Collection already exists.")


def upsert_documents(documents: list[dict]) -> None:
    points = [
        PointStruct(
            id=document["id"],
            vector=document["embedding"],
            payload={
                "text": document["text"],
                **document["metadata"]
            }
        )
        for document in documents
    ]

    client.upsert(
        collection_name=settings.QDRANT_COLLECTION,
        points=points,
        wait=True
    )


def count_documents() -> int:
    result = client.count(
        collection_name=settings.QDRANT_COLLECTION,
        exact=True
    )

    return result.count


def search_documents(
    query_vector: list[float],
    limit: int = 5,
    filters: dict | None = None
) -> list[dict]:

    query_filter = None

    if filters:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key=key,
                    match=MatchValue(value=value)
                )
                for key, value in filters.items()
            ]
        )

    response = client.query_points(
        collection_name=settings.QDRANT_COLLECTION,
        query=query_vector,
        query_filter=query_filter,
        limit=limit,
        with_payload=True
    )

    return [
        {
            "id": point.id,
            "score": point.score,
            "payload": point.payload
        }
        for point in response.points
    ]
