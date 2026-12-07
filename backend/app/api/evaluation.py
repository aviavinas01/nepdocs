from fastapi import APIRouter

router = APIRouter(tags=["evaluation"])


@router.get("/evaluation/summary")
def evaluation_summary() -> dict:
    return {
        "status": "not_benchmarked",
        "indexed_documents": None,
        "indexed_chunks": None,
        "metrics": {},
        "message": "Evaluation metrics are not fabricated.",
    }