from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def testSwaggerUiIsServed() -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "swagger-ui" in response.text


def testRootServesChatPage() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "BBQ 챗봇 상담" in response.text


def testOpenApiHasAllTags() -> None:
    openApi = client.get("/openapi.json").json()
    tagNames = [tag["name"] for tag in openApi["tags"]]

    assert tagNames == ["health", "chat", "inquiry", "rag"]
    assert "/api/chat/ask" in openApi["paths"]
    assert "/api/inquiries" in openApi["paths"]
