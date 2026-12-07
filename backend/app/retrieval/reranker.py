from typing import Any


class OptionalCrossEncoderReranker:
    def __init__(self, enabled: bool = False) -> None:
        self.enabled = enabled

    def rerank(self, query: str, candidates: list[Any], limit: int = 8) -> list[Any]:
        if not self.enabled:
            return candidates[:limit]
        raise NotImplementedError(
            "Cross-encoder reranking is deferred until baseline hybrid retrieval "
            "is benchmarked."
        )