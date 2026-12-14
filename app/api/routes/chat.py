"""챗봇 API.

1단계 FAQ 키워드 고정 답변 → 2단계 직접 질문하기(RAG + LLM) → 3단계 1:1 문의하기(/api/inquiries)
"""

from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.schemas.chat import ChatRequest, ChatResponse, FaqCategory, FaqItem
from app.schemas.common import ErrorResponse
from app.services import faq_service, rag_service

router = APIRouter()


@router.get("/faqs", response_model=list[FaqCategory], summary="1단계: FAQ 유형·키워드 목록 조회")
def getFaqs() -> list[FaqCategory]:
    """웰컴 메시지에 버튼으로 보여 줄 FAQ 유형과 유형별 키워드 목록을 반환합니다."""
    return faq_service.getFaqCategories()


@router.get(
    "/faqs/{faqId}",
    response_model=FaqItem,
    summary="1단계: 키워드 고정 답변 조회",
    responses={404: {"model": ErrorResponse, "description": "없는 FAQ"}},
)
def getFaqAnswer(faqId: str) -> FaqItem:
    """키워드 버튼을 눌렀을 때 보여 줄 고정 답변을 반환합니다."""
    return faq_service.getFaqItem(faqId)


@router.post(
    "/ask",
    response_model=ChatResponse,
    summary="2단계: 직접 질문하기 (RAG + LLM 답변)",
    responses={502: {"model": ErrorResponse, "description": "LLM API 호출 실패"}},
)
async def askQuestion(request: ChatRequest) -> ChatResponse:
    """자유 질문을 임베딩해 Chroma DB에서 관련 문서를 찾고, 문서를 근거로 OpenAI LLM이 답변합니다.

    관련 문서가 없거나 상담이 필요한 질문이면 `needsInquiry=true`로 1:1 문의를 권합니다.
    """
    return await run_in_threadpool(rag_service.answerQuestion, request)
