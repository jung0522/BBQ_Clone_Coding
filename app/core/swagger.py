"""Swagger(OpenAPI) 문서 설정.

FastAPI에 넘길 문서 관련 옵션을 한곳에서 관리한다.
- Swagger UI: /docs
- ReDoc: /redoc
- OpenAPI JSON: /openapi.json
(경로는 .env의 DOCS_URL, REDOC_URL, OPENAPI_URL로 바꿀 수 있다.)
"""

from typing import Any

from app.core.config import Settings

API_DESCRIPTION = """
BBQ앱 '문의하기'를 고도화하는 **단계형 AI 상담 챗봇** API입니다.

| 단계 | 방식 | API |
| --- | --- | --- |
| 1 | FAQ 키워드 선택 → 즉시 답변 | `GET /api/chat/faqs` |
| 2 | 해결이 안 되면 → 자연어 질문 (RAG) | `POST /api/chat/ask` |
| 3 | 계속 미해결 → 상담원 연결 | `POST /api/chat/handoff` |
"""

OPENAPI_TAGS: list[dict[str, Any]] = [
    {"name": "health", "description": "서버 상태 확인"},
    {"name": "chat", "description": "단계형 상담 챗봇 (FAQ → RAG → 상담원 연결)"},
]

SWAGGER_UI_PARAMETERS: dict[str, Any] = {
    "docExpansion": "list",  # 태그별 API 목록을 펼친 상태로 표시
    "defaultModelsExpandDepth": 0,  # 하단 Schemas 영역은 접어 둠
    "displayRequestDuration": True,  # Try it out 응답 시간 표시
    "tryItOutEnabled": True,  # 바로 요청을 보낼 수 있게 함
    "filter": True,  # 상단 검색창
}


def getSwaggerOptions(settings: Settings) -> dict[str, Any]:
    """FastAPI(...)에 그대로 펼쳐 넣을 문서 옵션을 만든다.

    SWAGGER_ENABLED=false이면 문서 URL을 모두 끈다. (운영 환경용)
    """
    isEnabled = settings.swaggerEnabled

    return {
        "title": settings.appName,
        "version": settings.appVersion,
        "summary": "FAQ → RAG → 상담원 연결 단계형 AI 상담 챗봇",
        "description": API_DESCRIPTION,
        "openapi_tags": OPENAPI_TAGS,
        "swagger_ui_parameters": SWAGGER_UI_PARAMETERS,
        "docs_url": settings.docsUrl if isEnabled else None,
        "redoc_url": settings.redocUrl if isEnabled else None,
        "openapi_url": settings.openapiUrl if isEnabled else None,
    }
