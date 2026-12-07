import json
from collections.abc import Callable, Iterable
from pathlib import Path

from app.evaluation.dataset import EvaluationQuestion
from app.evaluation.metrics import (
    hit_rate_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def load_dataset(path: Path) -> list[EvaluationQuestion]:
    if not path.exists():
        return []
    if path.stat().st_size == 0:
        return []
    with path.open("r", encoding="utf-8") as source:
        payload = json.load(source)
    return [EvaluationQuestion.model_validate(item) for item in payload]


def benchmark(
    questions: Iterable[EvaluationQuestion],
    retrieve: Callable[[EvaluationQuestion], list[str]],
    k: int = 5,
) -> dict[str, float | int]:
    rows = list(questions)
    if not rows:
        return {
            "count": 0,
            "hit_rate_at_k": 0.0,
            "recall_at_k": 0.0,
            "precision_at_k": 0.0,
            "mrr_at_k": 0.0,
        }

    hits = 0.0
    recalls = 0.0
    precisions = 0.0
    rr = 0.0
    for question in rows:
        relevant = set(question.relevant_chunk_ids)
        retrieved = retrieve(question)
        hits += hit_rate_at_k(relevant, retrieved, k)
        recalls += recall_at_k(relevant, retrieved, k)
        precisions += precision_at_k(relevant, retrieved, k)
        rr += reciprocal_rank(relevant, retrieved, k)

    count = len(rows)
    return {
        "count": count,
        "hit_rate_at_k": hits / count,
        "recall_at_k": recalls / count,
        "precision_at_k": precisions / count,
        "mrr_at_k": rr / count,
    }
