"""FastAPI 애플리케이션 진입점.

- /api/...      : REST API
- /docs         : Swagger UI
- /uploads/...  : 문의 첨부 이미지
- /             : 채팅 화면 (frontend 폴더)
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles

from app.api.router import apiRouter
from app.core.config import settings
from app.core.swagger import getSwaggerOptions
from app.services import embedding_service, ingest_service, inquiry_service

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """서버 시작 시 DB 테이블을 만들고, 문서를 임베딩해 Chroma DB에 적재한다."""
    inquiry_service.initDatabase()
    if settings.embedOnStartup:
        result = await run_in_threadpool(ingest_service.buildVectorIndex)
        # 인덱스가 최신이라 임베딩을 건너뛰어도, 첫 질문이 느리지 않도록 모델을 미리 올려 둔다.
        await run_in_threadpool(embedding_service.getEmbeddingModel)
        logger.info("RAG 준비 완료 (청크 %d개, 새로 임베딩: %s)", result.chunkCount, result.isRebuilt)
    yield


def createApp() -> FastAPI:
    app = FastAPI(**getSwaggerOptions(settings), lifespan=lifespan)
    app.include_router(apiRouter, prefix=settings.apiPrefix)

    uploadDir = Path(settings.uploadDir)
    uploadDir.mkdir(parents=True, exist_ok=True)
    app.mount(inquiry_service.UPLOAD_URL_PREFIX, StaticFiles(directory=uploadDir), name="uploads")

    # 마지막에 마운트해야 /api, /docs 경로를 가리지 않는다.
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    return app


app = createApp()
