from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def testHealthReturnsOk() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def testFaqListIsNotEmpty() -> None:
    response = client.get("/api/chat/faqs")

    assert response.status_code == 200
    assert len(response.json()) > 0
