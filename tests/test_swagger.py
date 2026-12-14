from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def testSwaggerUiIsServed() -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "swagger-ui" in response.text


def testRootRedirectsToDocs() -> None:
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def testOpenApiHasTagsAndChatPaths() -> None:
    openApi = client.get("/openapi.json").json()
    tagNames = [tag["name"] for tag in openApi["tags"]]

    assert tagNames == ["health", "chat"]
    assert "/api/chat/ask" in openApi["paths"]
    assert "501" in openApi["paths"]["/api/chat/ask"]["post"]["responses"]
