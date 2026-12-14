"""FAQ 고정 답변과 RAG 답변 흐름 테스트.

임베딩 모델·Chroma·OpenAI는 가짜 함수로 바꿔서 네트워크 없이 테스트한다.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import embedding_service, llm_client, rag_service, vector_store
from app.services.vector_store import SearchResult

client = TestClient(app)

SAMPLE_RESULT = SearchResult(
    chunkId="menu-0", text="[메뉴 정보] 테스트치킨\n가격: 20,000원", source="menu.json", title="메뉴 정보", score=0.8
)


@pytest.fixture
def fakeSearch(monkeypatch: pytest.MonkeyPatch) -> list[SearchResult]:
    searchResults: list[SearchResult] = []
    monkeypatch.setattr(embedding_service, "embedQuery", lambda text: [0.0])
    monkeypatch.setattr(vector_store, "searchSimilar", lambda queryEmbedding, topK: searchResults)
    monkeypatch.setattr(vector_store, "findMenuChunks", lambda normalizedQuestion: [])
    return searchResults


def askQuestion(message: str) -> dict:
    response = client.post("/api/chat/ask", json={"sessionId": "test-session", "message": message})
    assert response.status_code == 200
    return response.json()


def testFaqCategoriesAreLoaded() -> None:
    categories = client.get("/api/chat/faqs").json()

    assert categories[0]["categoryId"] == "delivery"
    assert categories[0]["items"][0]["keyword"] == "배달 지연"


def testFaqAnswerById() -> None:
    response = client.get("/api/chat/faqs/delivery-01")

    assert response.status_code == 200
    assert response.json()["answer"] == "테스트용 고정 답변입니다."


def testUnknownFaqReturns404() -> None:
    assert client.get("/api/chat/faqs/unknown").status_code == 404


def testAskWithoutContextSuggestsInquiry(fakeSearch: list[SearchResult]) -> None:
    body = askQuestion("오늘 날씨 어때?")

    assert body["needsInquiry"] is True
    assert body["sources"] == []


def testAskWithoutApiKeyShowsFoundDocuments(fakeSearch: list[SearchResult]) -> None:
    fakeSearch.append(SAMPLE_RESULT)

    body = askQuestion("테스트치킨 얼마야?")

    assert "OPENAI_API_KEY" in body["answer"]
    assert body["sources"][0]["source"] == "menu.json"


def testAskWithLlmUsesContextAndStripsMarker(fakeSearch: list[SearchResult], monkeypatch: pytest.MonkeyPatch) -> None:
    fakeSearch.append(SAMPLE_RESULT)
    capturedMessages: list[dict[str, str]] = []

    def fakeGenerateAnswer(systemPrompt: str, messages: list[dict[str, str]]) -> str:
        capturedMessages.extend(messages)
        return f"테스트치킨은 20,000원이에요. {rag_service.INQUIRY_MARKER}"

    monkeypatch.setattr(llm_client, "isLlmConfigured", lambda: True)
    monkeypatch.setattr(llm_client, "generateAnswer", fakeGenerateAnswer)

    body = askQuestion("테스트치킨 얼마야?")

    assert body["answer"] == "테스트치킨은 20,000원이에요."
    assert body["needsInquiry"] is True
    assert "가격: 20,000원" in capturedMessages[-1]["content"]


def testLowScoreDocumentsAreIgnored(fakeSearch: list[SearchResult]) -> None:
    fakeSearch.append(SearchResult(chunkId="x", text="관련 없음", source="a.md", title="A", score=0.01))

    assert askQuestion("아무 질문")["needsInquiry"] is True


def testMenuNameMatchComesFirstWithoutDuplicates(
    fakeSearch: list[SearchResult], monkeypatch: pytest.MonkeyPatch
) -> None:
    menuResult = SearchResult(
        chunkId="menu-9", text="[메뉴 정보] 뿜치킹", source="menu.json", title="메뉴 정보", score=1.0
    )
    otherResult = SearchResult(
        chunkId="faq-1", text="알레르기 안내", source="faq.json", title="자주 묻는 질문", score=0.5
    )
    fakeSearch.extend([otherResult, menuResult])
    receivedQuestions: list[str] = []

    def fakeFindMenuChunks(normalizedQuestion: str) -> list[SearchResult]:
        receivedQuestions.append(normalizedQuestion)
        return [menuResult]

    monkeypatch.setattr(vector_store, "findMenuChunks", fakeFindMenuChunks)

    results = rag_service.searchRelevantChunks("뿜치킹 알레르기 알려줘!")

    assert receivedQuestions == ["뿜치킹알레르기알려줘"]
    assert [result.chunkId for result in results] == ["menu-9", "faq-1"]


def testLlmErrorReturns502WithMessage(fakeSearch: list[SearchResult], monkeypatch: pytest.MonkeyPatch) -> None:
    fakeSearch.append(SAMPLE_RESULT)

    def failingGenerateAnswer(systemPrompt: str, messages: list[dict[str, str]]) -> str:
        raise RuntimeError("network down")

    monkeypatch.setattr(llm_client, "isLlmConfigured", lambda: True)
    monkeypatch.setattr(llm_client, "generateAnswer", failingGenerateAnswer)

    response = client.post("/api/chat/ask", json={"sessionId": "test-session", "message": "테스트치킨 얼마야?"})

    assert response.status_code == 502
    assert response.json()["detail"] == "AI 답변을 가져오지 못했어요. 잠시 후 다시 시도해 주세요."
