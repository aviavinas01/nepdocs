from app.retrieval.vector_store import NepDocsVectorStore
from qdrant_client import QdrantClient


class FakeQdrantClient:
    def __init__(self) -> None:
        self.upserted = []
        self.deleted = None

    def collection_exists(self, name: str) -> bool:
        return False

    def create_collection(self, **kwargs) -> None:
        self.created = kwargs

    def upsert(self, **kwargs) -> None:
        self.upserted.append(kwargs)

    def delete(self, **kwargs) -> None:
        self.deleted = kwargs


def test_vector_store_creates_collection_and_upserts_chunks() -> None:
    client = FakeQdrantClient()
    store = NepDocsVectorStore(client)
    store.ensure_collection(1024)
    store.upsert_chunks(
        [
            {
                "chunk_id": "11111111-1111-1111-1111-111111111111",
                "document_id": "doc-1",
                "document_version": "1",
                "text_original": "कर दफा",
            }
        ],
        [[0.1, 0.2]],
    )

    assert "vectors_config" in client.created
    assert len(client.upserted) == 1


def test_vector_store_rejects_points_without_matching_vectors() -> None:
    store = NepDocsVectorStore(FakeQdrantClient())

    try:
        store.upsert_chunks([{"chunk_id": "one"}], [])
    except ValueError as exc:
        assert "equal lengths" in str(exc)
    else:
        raise AssertionError("Expected mismatched points and vectors to be rejected")


def test_in_memory_qdrant_upsert_and_search() -> None:
    client = QdrantClient(":memory:")
    store = NepDocsVectorStore(client)
    store.ensure_collection(2)
    store.upsert_chunks(
        [
            {
                "chunk_id": "22222222-2222-2222-2222-222222222222",
                "document_id": "doc-1",
                "document_version": "1",
                "text_original": "आयकर",
            }
        ],
        [[1.0, 0.0]],
    )

    results = store.search([1.0, 0.0], limit=1)

    assert len(results) == 1
    assert results[0].payload["text_original"] == "आयकर"
