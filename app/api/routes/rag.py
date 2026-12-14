"""RAG 인덱스 상태 확인 · 재임베딩 (로컬 개발용)."""

from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.core.config import settings
from app.schemas.chat import RagStatusResponse
from app.services import ingest_service, llm_client, vector_store

router = APIRouter()


def buildStatus() -> RagStatusResponse:
    return RagStatusResponse(
        embeddingModel=settings.embeddingModelName,
        chunkCount=vector_store.countChunks(),
        llmModel=settings.llmModel,
        isLlmConfigured=llm_client.isLlmConfigured(),
    )


@router.get("/status", response_model=RagStatusResponse, summary="임베딩·LLM 연결 상태")
def getRagStatus() -> RagStatusResponse:
    """임베딩 모델, Chroma DB 청크 수, OpenAI 키 설정 여부를 확인합니다."""
    return buildStatus()


@router.post("/reindex", response_model=RagStatusResponse, summary="문서 다시 임베딩")
async def reindexDocuments() -> RagStatusResponse:
    """data/docs와 data/faq.json을 수정한 뒤 서버를 재시작하지 않고 다시 임베딩합니다."""
    await run_in_threadpool(ingest_service.buildVectorIndex, True)
    return buildStatus()
