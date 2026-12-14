"""Chroma DB 벡터 저장소.

임베딩은 embedding_service에서 직접 만들어 넣고, Chroma는 저장·검색만 맡는다.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import TYPE_CHECKING

from app.core.config import settings
from app.services.document_loader import isMenuMentioned

if TYPE_CHECKING:
    from chromadb.api import ClientAPI
    from chromadb.api.models.Collection import Collection


@dataclass
class SearchResult:
    chunkId: str
    text: str
    source: str
    title: str
    score: float  # 코사인 유사도 (1에 가까울수록 비슷함)


@lru_cache
def getChromaClient() -> "ClientAPI":
    import chromadb

    return chromadb.PersistentClient(path=settings.chromaPath)


def getCollection() -> "Collection":
    return getChromaClient().get_or_create_collection(
        name=settings.chromaCollection,
        metadata={"hnsw:space": "cosine"},
    )


def resetCollection() -> "Collection":
    client = getChromaClient()
    if settings.chromaCollection in [collection.name for collection in client.list_collections()]:
        client.delete_collection(settings.chromaCollection)
    return getCollection()


def addChunks(
    chunkIds: list[str], texts: list[str], metadatas: list[dict[str, str]], embeddings: list[list[float]]
) -> None:
    getCollection().add(ids=chunkIds, documents=texts, metadatas=metadatas, embeddings=embeddings)


def countChunks() -> int:
    return getCollection().count()


def findMenuChunks(normalizedQuestion: str) -> list[SearchResult]:
    """질문에 메뉴 이름이 그대로 들어 있으면 그 메뉴 청크를 찾는다. (키워드 검색)

    임베딩 검색은 '뿜치킹'처럼 고유한 메뉴 이름을 놓칠 수 있어 함께 사용한다.
    """
    collection = getCollection()
    if collection.count() == 0:
        return []

    menuChunks = collection.get(where={"menuKey": {"$ne": ""}}, include=["documents", "metadatas"])
    matched: list[tuple[str, SearchResult]] = []
    for chunkId, text, metadata in zip(
        menuChunks["ids"], menuChunks["documents"], menuChunks["metadatas"], strict=True
    ):
        menuKey = str(metadata.get("menuKey", ""))
        if menuKey and isMenuMentioned(menuKey, normalizedQuestion):
            result = SearchResult(
                chunkId=chunkId,
                text=text,
                source=str(metadata.get("source", "")),
                title=str(metadata.get("title", "")),
                score=1.0,
            )
            matched.append((menuKey, result))
    # 긴 이름이 먼저: '뿜치킹모둠감자튀김'이 '뿜치킹'보다 정확한 매칭
    matched.sort(key=lambda item: len(item[0]), reverse=True)
    return [result for _, result in matched]


def searchSimilar(queryEmbedding: list[float], topK: int) -> list[SearchResult]:
    collection = getCollection()
    if collection.count() == 0:
        return []

    result = collection.query(
        query_embeddings=[queryEmbedding],
        n_results=min(topK, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    searchResults: list[SearchResult] = []
    for chunkId, text, metadata, distance in zip(
        result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0], strict=True
    ):
        searchResults.append(
            SearchResult(
                chunkId=chunkId,
                text=text,
                source=str(metadata.get("source", "")),
                title=str(metadata.get("title", "")),
                score=round(1 - distance, 4),
            )
        )
    return searchResults
