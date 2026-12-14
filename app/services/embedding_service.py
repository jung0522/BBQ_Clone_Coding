"""Hugging Face 임베딩 모델 (sentence-transformers).

기본 모델: jhgan/ko-sroberta-multitask (한국어 문장 임베딩, 768차원)
처음 실행할 때 Hugging Face Hub에서 모델을 내려받아 캐시에 저장한다.
"""

import logging
from functools import lru_cache
from typing import TYPE_CHECKING

from app.core.config import settings

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


@lru_cache
def getEmbeddingModel() -> "SentenceTransformer":
    # 무거운 라이브러리라 실제로 필요할 때 import 한다.
    from sentence_transformers import SentenceTransformer

    logger.info("임베딩 모델 로딩: %s", settings.embeddingModelName)
    return SentenceTransformer(settings.embeddingModelName)


def embedTexts(texts: list[str]) -> list[list[float]]:
    """문장 목록을 정규화된 벡터 목록으로 바꾼다. (코사인 유사도용)"""
    if not texts:
        return []
    vectors = getEmbeddingModel().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def embedQuery(text: str) -> list[float]:
    return embedTexts([text])[0]
