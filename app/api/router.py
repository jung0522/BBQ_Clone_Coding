"""도메인별 라우터를 하나로 묶는다."""

from fastapi import APIRouter

from app.api.routes import chat, health

apiRouter = APIRouter()
apiRouter.include_router(health.router, tags=["health"])
apiRouter.include_router(chat.router, prefix="/chat", tags=["chat"])
