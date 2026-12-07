from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_returns_structured_insufficient_evidence_refusal() -> None:
    response = client.post("/api/v1/chat", json={"question": "आयकर दफा ११ के हो?"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["evidence_status"] == "insufficient"
    assert payload["citations"] == []


def test_upload_rejects_non_pdf_extension() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )

    assert response.status_code == 400


def test_upload_rejects_invalid_pdf_content() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("fake.pdf", b"not a pdf", "application/pdf")},
    )

    assert response.status_code == 400


def test_evaluation_summary_does_not_fabricate_metrics() -> None:
    response = client.get("/api/v1/evaluation/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "not_benchmarked"
    assert payload["metrics"] == {}
