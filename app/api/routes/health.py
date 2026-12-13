"""서버 상태 확인."""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health")
def getHealth() -> dict[str, str]:
    return {"status": "ok", "env": settings.appEnv, "version": settings.appVersion}
