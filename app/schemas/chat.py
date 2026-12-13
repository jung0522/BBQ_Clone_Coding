"""챗봇 요청/응답 스키마.

JSON 필드도 camelCase로 주고받는다.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class ResponseStage(StrEnum):
    """단계형 응답 구조: FAQ → RAG → 상담원."""

    FAQ = "faq"
    RAG = "rag"
    AGENT = "agent"


class FaqItem(BaseModel):
    faqId: str
    keyword: str
    question: str
    answer: str


class ChatRequest(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID")
    message: str = Field(..., min_length=1, description="사용자 질문")


class ChatResponse(BaseModel):
    sessionId: str
    stage: ResponseStage
    answer: str
    sources: list[str] = Field(default_factory=list, description="RAG 답변 근거 문서")


class HandoffRequest(BaseModel):
    sessionId: str
    reason: str | None = None


class HandoffResponse(BaseModel):
    sessionId: str
    ticketId: str
    message: str
