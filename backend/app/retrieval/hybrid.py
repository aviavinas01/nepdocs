def reciprocal_rank_fusion(
    dense_indices: list[int],
    bm25_indices: list[int],
    k: int = 60,
    dense_weight: float = 1.0,
    bm25_weight: float = 1.0,
) -> list[tuple[int, float]]:
    scores: dict[int, float] = {}
    for rank, index in enumerate(dense_indices, start=1):
        scores[index] = scores.get(index, 0.0) + dense_weight / (k + rank)
    for rank, index in enumerate(bm25_indices, start=1):
        scores[index] = scores.get(index, 0.0) + bm25_weight / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


class HybridRetriever:
    def fuse(
        self,
        dense_indices: list[int],
        bm25_indices: list[int],
        k: int = 60,
    ) -> list[tuple[int, float]]:
        return reciprocal_rank_fusion(dense_indices, bm25_indices, k=k)