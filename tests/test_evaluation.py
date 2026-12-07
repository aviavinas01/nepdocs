from app.evaluation.benchmark import benchmark
from app.evaluation.dataset import EvaluationQuestion
from app.evaluation.metrics import (
    hit_rate_at_k,
    reciprocal_rank,
)


def test_evaluation_metrics_on_synthetic_data_only() -> None:
    assert hit_rate_at_k({"chunk-1"}, ["chunk-2", "chunk-1"], k=5) == 1.0
    assert reciprocal_rank({"chunk-1"}, ["chunk-2", "chunk-1"], k=5) == 0.5


def test_benchmark_empty_dataset_is_explicitly_not_measured() -> None:
    result = benchmark([], lambda _: [])

    assert result["count"] == 0
    assert result["hit_rate_at_k"] == 0.0


def test_benchmark_accepts_synthetic_labelled_question() -> None:
    question = EvaluationQuestion(
        id="synthetic-1",
        question="Test query",
        language="en",
        category="synthetic",
        relevant_chunk_ids=["chunk-1"],
        answerable=True,
        expected_evidence="Synthetic evidence only.",
    )
    result = benchmark([question], lambda _: ["chunk-1"])

    assert result["count"] == 1
    assert result["hit_rate_at_k"] == 1.0
