"""2단계: 문서 검색(Chroma DB) + OpenAI LLM 답변 생성 (RAG).

1. 질문에 메뉴 이름이 있으면 해당 메뉴 청크를 먼저 가져온다. (키워드 검색)
2. 질문을 Hugging Face 임베딩 모델로 벡터화해 Chroma DB에서 비슷한 청크 검색 (유사도 RAG_MIN_SCORE 이상)
3. 두 결과를 합친 문서를 근거로 LLM이 치킨·BBQ 도메인 답변 생성
4. 근거가 없거나 LLM이 답할 수 없으면 1:1 문의를 권한다.
"""

import logging

from fastapi import HTTPException, status

from app.core.config import settings
from app.schemas.chat import ChatRequest, ChatResponse, ResponseStage, SourceItem
from app.services import embedding_service, llm_client, vector_store
from app.services.document_loader import normalizeMenuName
from app.services.vector_store import SearchResult

logger = logging.getLogger(__name__)

INQUIRY_MARKER = "[문의필요]"
MAX_HISTORY_MESSAGES = 6
MAX_MENU_MATCHES = 3

SYSTEM_PROMPT = f"""너는 치킨 프랜차이즈 BBQ 앱의 고객 상담 챗봇 '황닭이'야. 이름을 물으면 황닭이라고 소개한다.

[답변 규칙]
- 아래 [참고 문서]에 있는 내용만 근거로 한국어로 답한다. 문서에 없는 가격·원산지·알레르기·정책은 지어내지 않는다.
- 메뉴 이름은 [참고 문서]에 적힌 이름 그대로만 쓴다.
  문서에 없는 메뉴(예: 문서에 없는 '순살치킨')를 만들어 내거나 이름을 바꾸지 않는다.
- 메뉴를 추천할 때는 [메뉴 추천] 목록에서 조건에 맞는 메뉴를 1~3개 골라 이름과 가격을 함께 알려 준다.
  옵션 변경이 필요한 경우(예: 황금올리브치킨™ 순살 변경 +2,000원)는 옵션과 추가 금액도 함께 안내한다.
- 옵션을 더한 가격은 문서에 적힌 '합계'나 '→' 뒤 금액을 그대로 쓰고, 직접 계산하거나 다른 메뉴도 같다고 추측하지 않는다.
- 신메뉴·콜라보·행사 메뉴는 판매 기간과 증정 혜택이 문서에 있으면 함께 알려 준다.
- 질문이 여러 개면 각각 나눠서 답한다.
- 친절한 존댓말(~해요)로 3~7문장 이내로 짧게 답한다.
- 가격은 홈페이지 기준이며 매장마다 다를 수 있다는 점을 필요하면 덧붙인다.
- 알레르기 질문에는 문서의 성분을 그대로 알려 준다.
  문서에 '표기되지 않음'이면 성분을 추측하지 말고 매장 확인을 안내한다.
- 치킨·BBQ와 관련 없는 질문은 정중히 BBQ 관련 질문을 부탁한다.
- 문서로 답할 수 없거나 주문 내역 확인·환불·불만 처리처럼 상담원이 필요한 경우에는
  고객센터(1588-9282) 또는 1:1 문의를 안내하고, 답변 맨 끝에 {INQUIRY_MARKER} 를 붙인다.
"""

NO_CONTEXT_ANSWER = (
    "죄송해요, 관련된 안내 자료를 찾지 못했어요. 😢\n"
    "메뉴·주문·배달처럼 BBQ 관련 내용으로 다시 질문해 주시거나, "
    "'문의하기'로 1:1 문의를 남겨 주시면 확인 후 답변드릴게요."
)

LLM_NOT_CONFIGURED_ANSWER = (
    "아직 AI 답변 기능이 연결되지 않았어요. (.env에 OPENAI_API_KEY 설정 필요)\n"
    "아래는 질문과 관련해 찾은 자료예요.\n\n{context}"
)


def buildContext(searchResults: list[SearchResult]) -> str:
    return "\n\n".join(f"(문서 {index + 1}) {result.text}" for index, result in enumerate(searchResults))


def buildMessages(request: ChatRequest, context: str) -> list[dict[str, str]]:
    messages = [{"role": item.role, "content": item.content} for item in request.history[-MAX_HISTORY_MESSAGES:]]
    messages.append({"role": "user", "content": f"[참고 문서]\n{context}\n\n[고객 질문]\n{request.message}"})
    return messages


def toSourceItems(searchResults: list[SearchResult]) -> list[SourceItem]:
    """같은 문서는 한 번만, 가장 높은 유사도로 보여 준다."""
    bestBySource: dict[str, SourceItem] = {}
    for result in searchResults:
        current = bestBySource.get(result.source)
        if current is None or result.score > current.score:
            bestBySource[result.source] = SourceItem(title=result.title, source=result.source, score=result.score)
    return sorted(bestBySource.values(), key=lambda item: item.score, reverse=True)


def searchRelevantChunks(question: str) -> list[SearchResult]:
    """하이브리드 검색: 메뉴 이름 키워드 매칭 + 임베딩 유사도 검색."""
    menuResults = vector_store.findMenuChunks(normalizeMenuName(question))[:MAX_MENU_MATCHES]

    queryEmbedding = embedding_service.embedQuery(question)
    vectorResults = [
        result
        for result in vector_store.searchSimilar(queryEmbedding, topK=settings.ragTopK)
        if result.score >= settings.ragMinScore
    ]

    matchedIds = {result.chunkId for result in menuResults}
    return menuResults + [result for result in vectorResults if result.chunkId not in matchedIds]


def answerQuestion(request: ChatRequest) -> ChatResponse:
    searchResults = searchRelevantChunks(request.message)
    if not searchResults:
        return ChatResponse(
            sessionId=request.sessionId, stage=ResponseStage.RAG, answer=NO_CONTEXT_ANSWER, needsInquiry=True
        )

    context = buildContext(searchResults)
    sources = toSourceItems(searchResults)

    if not llm_client.isLlmConfigured():
        return ChatResponse(
            sessionId=request.sessionId,
            stage=ResponseStage.RAG,
            answer=LLM_NOT_CONFIGURED_ANSWER.format(context=context),
            sources=sources,
        )

    try:
        answer = llm_client.generateAnswer(SYSTEM_PROMPT, buildMessages(request, context))
    except Exception as error:  # OpenAI 네트워크·인증·한도 오류 등
        logger.warning("LLM 호출 실패: %s", type(error).__name__)
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=llm_client.describeError(error)) from error

    needsInquiry = INQUIRY_MARKER in answer
    return ChatResponse(
        sessionId=request.sessionId,
        stage=ResponseStage.RAG,
        answer=answer.replace(INQUIRY_MARKER, "").strip(),
        sources=sources,
        needsInquiry=needsInquiry,
    )
