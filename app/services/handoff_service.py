"""3단계: 미해결 대화를 상담원에게 전달."""

from fastapi import HTTPException, status

from app.schemas.chat import HandoffRequest, HandoffResponse


def createHandoff(request: HandoffRequest) -> HandoffResponse:
    # TODO: 대화 내역 저장 + 상담 티켓 생성 (운영시간 외에는 접수 후 다음 날 연결)
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="상담원 연결은 아직 구현되지 않았습니다.")
