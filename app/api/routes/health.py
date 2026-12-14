"""서버 상태 확인."""

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="서버 상태 확인")
def getHealth() -> HealthResponse:
    """서버가 정상 동작 중인지 확인합니다."""
    return HealthResponse(status="ok", env=settings.appEnv, version=settings.appVersion)
