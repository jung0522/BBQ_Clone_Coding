"""2단계: 문서 검색(Vector DB) + LLM 답변 생성."""

from fastapi import HTTPException, status

from app.schemas.chat import ChatRequest, ChatResponse


def answerQuestion(request: ChatRequest) -> ChatResponse:
    # TODO: 문서 임베딩 → Vector DB 검색 → LLM 프롬프트 구성 → 답변 생성
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="RAG 답변은 아직 구현되지 않았습니다.")
