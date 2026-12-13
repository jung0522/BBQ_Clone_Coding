"""FastAPI 애플리케이션 진입점."""

from fastapi import FastAPI

from app.api.router import apiRouter
from app.core.config import settings


def createApp() -> FastAPI:
    app = FastAPI(
        title=settings.appName,
        version=settings.appVersion,
        description="BBQ AI 상담 챗봇 API (FAQ → RAG → 상담원 연결)",
    )
    app.include_router(apiRouter, prefix=settings.apiPrefix)
    return app


app = createApp()
