from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models


class NepDocsVectorStore:
    def __init__(
        self,
        client: QdrantClient,
        collection_name: str = "nepdocs_chunks",
    ) -> None:
        self.client = client
        self.collection_name = collection_name

    def ensure_collection(self, vector_dimension: int) -> None:
        exists = self.client.collection_exists(self.collection_name)
        if exists:
            info = self.client.get_collection(self.collection_name)
            existing = info.config.params.vectors
            if hasattr(existing, "size") and existing.size != vector_dimension:
                raise RuntimeError(
                    f"Collection dimension {existing.size} differs from model dimension "
                    f"{vector_dimension}; re-create under a model-specific collection."
                )
            return
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(
                size=vector_dimension,
                distance=models.Distance.COSINE,
            ),
        )

    def upsert_chunks(
        self,
        points: list[dict[str, Any]],
        vectors: list[list[float]],
    ) -> None:
        if len(points) != len(vectors):
            raise ValueError("Points and vectors must have equal lengths.")
        qdrant_points = [
            models.PointStruct(
                id=point["chunk_id"],
                vector=vector,
                payload=point,
            )
            for point, vector in zip(points, vectors, strict=True)
        ]
        self.client.upsert(
            collection_name=self.collection_name,
            points=qdrant_points,
        )

    def search(
        self,
        vector: list[float],
        limit: int = 10,
        query_filter: models.Filter | None = None,
    ) -> list[models.ScoredPoint]:
        return self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            limit=limit,
            query_filter=query_filter,
        ).points

    def delete_document_version(self, document_id: str, document_version: str) -> None:
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(value=document_id),
                        ),
                        models.FieldCondition(
                            key="document_version",
                            match=models.MatchValue(value=document_version),
                        ),
                    ]
                )
            ),
        )
