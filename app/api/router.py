"""도메인별 라우터를 하나로 묶는다."""

from fastapi import APIRouter

from app.api.routes import chat, health, inquiry, rag

apiRouter = APIRouter()
apiRouter.include_router(health.router, tags=["health"])
apiRouter.include_router(chat.router, prefix="/chat", tags=["chat"])
apiRouter.include_router(inquiry.router, prefix="/inquiries", tags=["inquiry"])
apiRouter.include_router(rag.router, prefix="/rag", tags=["rag"])
