import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.evaluation.benchmark import benchmark, load_dataset


def main() -> None:
    dataset_path = ROOT / "data" / "evaluation" / "evaluation-dataset.json"
    questions = load_dataset(dataset_path)
    report = {
        "status": "not_benchmarked",
        "dataset": str(dataset_path),
        "dataset_size": len(questions),
        "dense": benchmark(questions, lambda _: []),
        "bm25": benchmark(questions, lambda _: []),
        "hybrid_rrf": benchmark(questions, lambda _: []),
        "methodology": "No metrics were measured until ground truth is manually verified.",
    }
    output_path = ROOT / "data" / "evaluation" / "evaluation-report.json"
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
