"""문서 임베딩 → Chroma DB 적재.

서버가 시작될 때 실행된다. 원본 문서와 임베딩 모델이 바뀌지 않았으면 다시 임베딩하지 않는다.
"""

import hashlib
import logging
from dataclasses import dataclass
from pathlib import Path

from app.core.config import settings
from app.services import document_loader, embedding_service, vector_store

logger = logging.getLogger(__name__)

FINGERPRINT_FILE_NAME = "fingerprint.txt"


@dataclass
class IndexResult:
    chunkCount: int
    isRebuilt: bool


INDEX_VERSION = "2"  # 청크 형식(메타데이터 등)이 바뀌면 올려서 다시 임베딩하게 한다.


def computeFingerprint() -> str:
    """원본 파일 내용 + 임베딩 모델 이름 + 인덱스 형식 버전으로 지문을 만든다."""
    digest = hashlib.sha256(f"{settings.embeddingModelName}:{INDEX_VERSION}".encode())
    for sourceFile in document_loader.listSourceFiles():
        digest.update(sourceFile.name.encode("utf-8"))
        digest.update(sourceFile.read_bytes())
    return digest.hexdigest()


def getFingerprintPath() -> Path:
    return Path(settings.chromaPath) / FINGERPRINT_FILE_NAME


def isIndexUpToDate(fingerprint: str) -> bool:
    fingerprintPath = getFingerprintPath()
    if not fingerprintPath.exists() or vector_store.countChunks() == 0:
        return False
    return fingerprintPath.read_text(encoding="utf-8").strip() == fingerprint


def buildVectorIndex(force: bool = False) -> IndexResult:
    fingerprint = computeFingerprint()
    if not force and isIndexUpToDate(fingerprint):
        chunkCount = vector_store.countChunks()
        logger.info("임베딩 인덱스가 최신 상태입니다. (청크 %d개)", chunkCount)
        return IndexResult(chunkCount=chunkCount, isRebuilt=False)

    chunks = document_loader.loadAllChunks()
    vector_store.resetCollection()
    if not chunks:
        logger.warning("임베딩할 문서가 없습니다. %s 와 %s 를 확인하세요.", settings.docsPath, settings.faqPath)
        return IndexResult(chunkCount=0, isRebuilt=True)

    logger.info("문서 %d개 청크 임베딩 시작 (모델: %s)", len(chunks), settings.embeddingModelName)
    embeddings = embedding_service.embedTexts([chunk.text for chunk in chunks])
    vector_store.addChunks(
        chunkIds=[chunk.chunkId for chunk in chunks],
        texts=[chunk.text for chunk in chunks],
        metadatas=[{"source": chunk.source, "title": chunk.title, "menuKey": chunk.menuKey} for chunk in chunks],
        embeddings=embeddings,
    )

    fingerprintPath = getFingerprintPath()
    fingerprintPath.parent.mkdir(parents=True, exist_ok=True)
    fingerprintPath.write_text(fingerprint, encoding="utf-8")
    logger.info("임베딩 완료: 청크 %d개를 Chroma DB에 저장했습니다.", len(chunks))
    return IndexResult(chunkCount=len(chunks), isRebuilt=True)
