"""API tests that avoid loading the embedding model."""

from fastapi.testclient import TestClient

from app.main import app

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


def test_ask_without_documents_returns_no_match(monkeypatch) -> None:
    monkeypatch.setattr("app.main.get_knowledge_base", lambda: EmptyKnowledgeBase())
    response = client.post("/ask", json={"question": "What is this document about?"})

    assert response.status_code == 200
    assert response.json()["mode"] == "no_match"
    assert response.json()["sources"] == []


def test_rejects_non_pdf_upload(monkeypatch) -> None:
    monkeypatch.setattr("app.main.get_knowledge_base", lambda: EmptyKnowledgeBase())
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )

    assert response.status_code == 415
