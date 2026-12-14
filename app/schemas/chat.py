"""챗봇 요청/응답 스키마.

JSON 필드도 camelCase로 주고받는다.
Field의 description·examples는 Swagger 문서에 그대로 표시된다.
"""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class ResponseStage(StrEnum):
    """단계형 응답 구조: FAQ → RAG → 1:1 문의."""

    FAQ = "faq"
    RAG = "rag"
    INQUIRY = "inquiry"


class FaqItem(BaseModel):
    faqId: str = Field(..., description="FAQ ID", examples=["delivery-02"])
    keyword: str = Field(..., description="FAQ 키워드 (버튼에 표시)", examples=["배달 지연"])
    question: str = Field(..., description="대표 질문", examples=["배달이 늦어지고 있어요."])
    answer: str = Field(
        ..., description="고정 답변", examples=["배달 시간은 날씨나 매장 사정에 따라 늦어질 수 있어요."]
    )


class FaqCategory(BaseModel):
    categoryId: str = Field(..., description="FAQ 유형 ID", examples=["delivery"])
    name: str = Field(..., description="FAQ 유형 이름", examples=["배달 문의"])
    icon: str = Field(default="", description="버튼 아이콘(이모지)", examples=["🛵"])
    items: list[FaqItem] = Field(default_factory=list, description="유형에 속한 키워드 목록")


class ChatHistoryMessage(BaseModel):
    role: Literal["user", "assistant"] = Field(..., description="말한 사람", examples=["user"])
    content: str = Field(..., description="메시지 내용", examples=["양념치킨 추천해 줘"])


class ChatRequest(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    message: str = Field(
        ..., min_length=1, max_length=500, description="사용자 질문", examples=["맵지 않은 순살 치킨 추천해 줘"]
    )
    history: list[ChatHistoryMessage] = Field(
        default_factory=list, max_length=20, description="직전 대화 (최근 순서대로, 선택)"
    )


class SourceItem(BaseModel):
    title: str = Field(..., description="근거 문서 제목", examples=["메뉴 정보"])
    source: str = Field(..., description="근거 파일 이름", examples=["menu.json"])
    score: float = Field(..., description="질문과의 유사도 (0~1)", examples=[0.62])


class ChatResponse(BaseModel):
    sessionId: str = Field(..., description="대화 세션 ID", examples=["session-1234"])
    stage: ResponseStage = Field(..., description="답변한 단계 (faq · rag · inquiry)", examples=[ResponseStage.RAG])
    answer: str = Field(
        ...,
        description="챗봇 답변",
        examples=["맵지 않은 순살 메뉴로는 황금올리브치킨™속안심(19,000원)을 추천해요."],
    )
    sources: list[SourceItem] = Field(default_factory=list, description="RAG 답변 근거 문서")
    needsInquiry: bool = Field(default=False, description="답을 찾지 못해 1:1 문의를 권하는지 여부")


class RagStatusResponse(BaseModel):
    embeddingModel: str = Field(..., description="Hugging Face 임베딩 모델", examples=["jhgan/ko-sroberta-multitask"])
    chunkCount: int = Field(..., description="Chroma DB에 저장된 청크 수", examples=[52])
    llmModel: str = Field(..., description="OpenAI 모델", examples=["gpt-4o-mini"])
    isLlmConfigured: bool = Field(..., description="OPENAI_API_KEY 설정 여부")
