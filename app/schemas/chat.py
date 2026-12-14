"""챗봇 요청/응답 스키마.

JSON 필드도 camelCase로 주고받는다.
Field의 description·examples는 Swagger 문서에 그대로 표시된다.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class ResponseStage(StrEnum):
    """단계형 응답 구조: FAQ → RAG → 상담원."""

    FAQ = "faq"
    RAG = "rag"
    AGENT = "agent"


class FaqItem(BaseModel):
    faqId: str = Field(..., description="FAQ ID", examples=["faq-001"])
    keyword: str = Field(..., description="FAQ 키워드 (버튼에 표시)", examples=["영업시간"])
    question: str = Field(..., description="대표 질문", examples=["매장 영업시간이 어떻게 되나요?"])
    answer: str = Field(
        ..., description="즉시 답변", examples=["매장마다 다릅니다. BBQ앱의 매장 찾기에서 확인해 주세요."]
    )


class ChatRequest(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    message: str = Field(
        ..., min_length=1, description="사용자 질문", examples=["황금올리브 치킨에 알레르기 유발 성분이 있나요?"]
    )


class ChatResponse(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    stage: ResponseStage = Field(..., description="답변한 단계 (faq · rag · agent)", examples=[ResponseStage.RAG])
    answer: str = Field(
        ...,
        description="챗봇 답변",
        examples=["메뉴별 알레르기 유발 성분은 BBQ앱 메뉴 상세의 원산지·알레르기 정보에서 확인할 수 있습니다."],
    )
    sources: list[str] = Field(default_factory=list, description="RAG 답변 근거 문서", examples=[["allergy_info.md"]])


class HandoffRequest(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    reason: str | None = Field(default=None, description="상담원 연결 사유", examples=["배달 지연 보상 문의"])


class HandoffResponse(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    ticketId: str = Field(..., description="상담 접수 번호", examples=["ticket-0001"])
    message: str = Field(..., description="안내 메시지", examples=["상담원에게 대화 내용을 전달했습니다."])
