"""챗봇 API.

1단계 FAQ 키워드 → 2단계 RAG 자연어 질문 → 3단계 상담원 연결.
초기 세팅 단계라 서비스 로직은 아직 구현하지 않았다.
"""

from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse, FaqItem, HandoffRequest, HandoffResponse
from app.services import faq_service, handoff_service, rag_service

router = APIRouter()


@router.get("/faqs", response_model=list[FaqItem])
def getFaqs() -> list[FaqItem]:
    """1단계: FAQ 키워드 목록."""
    return faq_service.getFaqList()


@router.post("/ask", response_model=ChatResponse)
def askQuestion(request: ChatRequest) -> ChatResponse:
    """2단계: 자연어 질문 → 문서 근거 기반 답변(RAG)."""
    return rag_service.answerQuestion(request)


@router.post("/handoff", response_model=HandoffResponse)
def requestHandoff(request: HandoffRequest) -> HandoffResponse:
    """3단계: 상담원 연결(대화 내용 전달)."""
    return handoff_service.createHandoff(request)
