"""여러 API가 함께 쓰는 공통 스키마."""

from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """HTTPException 응답 형태 ({"detail": "..."})."""

    detail: str = Field(..., description="에러 메시지", examples=["아직 구현되지 않았습니다."])


class HealthResponse(BaseModel):
    status: str = Field(..., description="서버 상태", examples=["ok"])
    env: str = Field(..., description="실행 환경", examples=["local"])
    version: str = Field(..., description="API 버전", examples=["0.1.0"])


NOT_IMPLEMENTED_RESPONSE: dict[int | str, dict[str, Any]] = {
    501: {"model": ErrorResponse, "description": "아직 구현되지 않은 기능"},
}
