"""챗봇 API.

1단계 FAQ 키워드 → 2단계 RAG 자연어 질문 → 3단계 상담원 연결.
초기 세팅 단계라 서비스 로직은 아직 구현하지 않았다.
"""

from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse, FaqItem, HandoffRequest, HandoffResponse
from app.schemas.common import NOT_IMPLEMENTED_RESPONSE
from app.services import faq_service, handoff_service, rag_service

router = APIRouter()


@router.get("/faqs", response_model=list[FaqItem], summary="1단계: FAQ 키워드 목록 조회")
def getFaqs() -> list[FaqItem]:
    """화면에 버튼으로 보여 줄 FAQ 키워드와 즉시 답변 목록을 반환합니다."""
    return faq_service.getFaqList()


@router.post(
    "/ask",
    response_model=ChatResponse,
    summary="2단계: 자연어 질문 (RAG 답변)",
    responses=NOT_IMPLEMENTED_RESPONSE,
)
def askQuestion(request: ChatRequest) -> ChatResponse:
    """FAQ로 해결되지 않은 질문을 받아, 관련 문서를 검색한 뒤 문서 근거 기반으로 답변합니다."""
    return rag_service.answerQuestion(request)


@router.post(
    "/handoff",
    response_model=HandoffResponse,
    summary="3단계: 상담원 연결",
    responses=NOT_IMPLEMENTED_RESPONSE,
)
def requestHandoff(request: HandoffRequest) -> HandoffResponse:
    """챗봇으로 해결되지 않은 대화를 상담원에게 전달하고 상담 접수 번호를 발급합니다."""
    return handoff_service.createHandoff(request)
