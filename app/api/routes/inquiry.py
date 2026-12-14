"""1:1 문의하기 API (문의 내역 · 글쓰기)."""

from typing import Annotated

from fastapi import APIRouter, File, Form, Query, UploadFile

from app.schemas.common import ErrorResponse
from app.schemas.inquiry import InquiryDetail, InquirySummary, InquiryType, InquiryTypeItem
from app.services import inquiry_service

router = APIRouter()

UserKeyQuery = Annotated[str, Query(min_length=8, max_length=64, description="브라우저별 사용자 키")]


@router.get("/types", response_model=list[InquiryTypeItem], summary="문의 유형 목록 (드롭다운)")
def getInquiryTypes() -> list[InquiryTypeItem]:
    """글쓰기 화면의 문의 유형 드롭다운에 보여 줄 값 목록입니다."""
    return [InquiryTypeItem(value=inquiryType.value) for inquiryType in InquiryType]


@router.get("", response_model=list[InquirySummary], summary="내 문의 내역 조회")
def getInquiries(userKey: UserKeyQuery) -> list[InquirySummary]:
    """최신 문의가 먼저 오도록 내 문의 목록을 반환합니다."""
    return inquiry_service.listInquiries(userKey)


@router.post(
    "",
    response_model=InquiryDetail,
    status_code=201,
    summary="문의 글쓰기 (이미지 첨부 가능)",
    responses={
        400: {"model": ErrorResponse, "description": "허용되지 않는 이미지 형식"},
        413: {"model": ErrorResponse, "description": "이미지 용량 초과"},
    },
)
async def createInquiry(
    userKey: Annotated[str, Form(min_length=8, max_length=64, description="브라우저별 사용자 키")],
    inquiryType: Annotated[InquiryType, Form(description="문의 유형")],
    title: Annotated[str, Form(min_length=1, max_length=50, description="제목")],
    content: Annotated[str, Form(min_length=1, max_length=1000, description="문의 내용")],
    image: Annotated[UploadFile | None, File(description="첨부 이미지 (선택, 5MB 이하)")] = None,
) -> InquiryDetail:
    """multipart/form-data로 문의를 등록합니다. 등록 직후 상태는 '답변대기'입니다."""
    return await inquiry_service.createInquiry(userKey, inquiryType, title.strip(), content.strip(), image)


@router.get(
    "/{inquiryId}",
    response_model=InquiryDetail,
    summary="문의 상세 조회",
    responses={404: {"model": ErrorResponse, "description": "없는 문의"}},
)
def getInquiry(inquiryId: int, userKey: UserKeyQuery) -> InquiryDetail:
    return inquiry_service.getInquiry(inquiryId, userKey)
