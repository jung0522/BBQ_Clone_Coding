"""1:1 문의하기 스키마."""

from enum import StrEnum

from pydantic import BaseModel, Field


class InquiryType(StrEnum):
    ORDER = "주문"
    DELIVERY = "배달"
    PICKUP = "포장"
    PRODUCT = "제품·품질"
    STORE = "매장·서비스"
    COUPON = "쿠폰·결제"
    BULK = "대량 구매"
    ETC = "기타"


class InquiryStatus(StrEnum):
    WAITING = "답변대기"
    ANSWERED = "답변완료"


class InquirySummary(BaseModel):
    inquiryId: int = Field(..., description="문의 번호", examples=[1])
    inquiryType: InquiryType = Field(..., description="문의 유형", examples=[InquiryType.DELIVERY])
    title: str = Field(..., description="제목", examples=["배달이 1시간째 오지 않아요"])
    status: InquiryStatus = Field(..., description="처리 상태", examples=[InquiryStatus.WAITING])
    hasImage: bool = Field(..., description="이미지 첨부 여부", examples=[False])
    createdAt: str = Field(..., description="작성 시각 (ISO 8601)", examples=["2026-12-15T13:20:00"])


class InquiryDetail(InquirySummary):
    content: str = Field(..., description="문의 내용", examples=["주문번호 12345, 배달 예정 시간이 한참 지났어요."])
    imageUrl: str | None = Field(default=None, description="첨부 이미지 주소", examples=["/uploads/abc.png"])
    answer: str | None = Field(default=None, description="상담원 답변", examples=[None])


class InquiryTypeItem(BaseModel):
    value: str = Field(..., description="문의 유형 값", examples=["배달"])
