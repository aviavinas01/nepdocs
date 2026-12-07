from typing import Any

from app.retrieval.embeddings import BgeM3Embedder
from app.retrieval.vector_store import NepDocsVectorStore


class DenseRetriever:
    def __init__(
        self,
        embedder: BgeM3Embedder,
        vector_store: NepDocsVectorStore,
    ) -> None:
        self.embedder = embedder
        self.vector_store = vector_store

    def search(
        self,
        query: str,
        limit: int = 10,
        query_filter: Any | None = None,
    ) -> list[Any]:
        vector = self.embedder.encode([query])[0].tolist()
        return self.vector_store.search(
            vector,
            limit=limit,
            query_filter=query_filter,
        )