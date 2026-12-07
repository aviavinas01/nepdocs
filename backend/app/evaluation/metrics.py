from collections.abc import Iterable


def hit_rate_at_k(relevant: set[str], retrieved: Iterable[str], k: int = 5) -> float:
    top_k = set(list(retrieved)[:k])
    return 1.0 if relevant and top_k.intersection(relevant) else 0.0


def recall_at_k(relevant: set[str], retrieved: Iterable[str], k: int = 5) -> float:
    if not relevant:
        return 0.0
    top_k = set(list(retrieved)[:k])
    return len(relevant.intersection(top_k)) / len(relevant)


def precision_at_k(relevant: set[str], retrieved: Iterable[str], k: int = 5) -> float:
    top_k = list(retrieved)[:k]
    if not top_k:
        return 0.0
    return len(relevant.intersection(top_k)) / len(top_k)


def reciprocal_rank(relevant: set[str], retrieved: Iterable[str], k: int = 5) -> float:
    for rank, chunk_id in enumerate(list(retrieved)[:k], start=1):
        if chunk_id in relevant:
            return 1.0 / rank
    return 0.0
