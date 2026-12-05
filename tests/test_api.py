"""API tests that avoid loading the embedding model."""

from fastapi.testclient import TestClient

from app.main import app
from app.services.knowledge_base import get_knowledge_base

client = TestClient(app)


class EmptyKnowledgeBase:
    def search(self, question: str, top_k: int | None = None) -> list[dict]:
        return []

    def list_documents(self) -> list[str]:
        return []


def test_health_check_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ask_without_documents_returns_no_match() -> None:
    app.dependency_overrides[get_knowledge_base] = lambda: EmptyKnowledgeBase()
    try:
        response = client.post("/ask", json={"question": "What is this document about?"})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["mode"] == "no_match"
    assert response.json()["sources"] == []


def test_rejects_non_pdf_upload() -> None:
    app.dependency_overrides[get_knowledge_base] = lambda: EmptyKnowledgeBase()
    try:
        response = client.post(
            "/documents/upload",
            files={"file": ("notes.txt", b"not a pdf", "text/plain")},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 415
