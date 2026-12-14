# 코딩 컨벤션

BBQ AI 상담 챗봇 프로젝트에서 코드를 작성할 때 지키는 규칙입니다.

## 1. 네이밍

| 대상 | 규칙 | 예시 |
| --- | --- | --- |
| 변수 | camelCase | `sessionId`, `faqList`, `topK` |
| 함수 · 메서드 | camelCase, 동사로 시작 | `getFaqCategories()`, `answerQuestion()`, `createInquiry()` |
| 클래스 · Pydantic 모델 · Enum | PascalCase | `ChatRequest`, `ResponseStage` |
| 상수 | UPPER_SNAKE_CASE | `SYSTEM_PROMPT`, `MAX_HISTORY_MESSAGES` |
| 모듈(파일) · 폴더 | snake_case | `faq_service.py`, `vector_store.py` |
| 환경 변수 | UPPER_SNAKE_CASE | `OPENAI_API_KEY`, `RAG_TOP_K` |
| 테스트 함수 | `test` + camelCase | `testHealthReturnsOk()` |

- 파이썬 기본 관례(PEP 8)는 snake_case이지만, **이 프로젝트는 변수·함수에 camelCase를 사용**합니다.
  API의 JSON 필드도 camelCase이므로 스키마 필드와 응답 키가 같아집니다.
- 파일·폴더는 import 경로가 되므로 snake_case를 유지합니다.
- 설정 값은 `config.py`에서 `Field(validation_alias="ENV_NAME")`로 환경 변수와 camelCase 필드를 연결합니다.

### 함수 이름 동사

| 동사 | 의미 |
| --- | --- |
| `get` | 조회 (`getFaqItem`) |
| `create` | 생성 (`createInquiry`) |
| `update` / `delete` | 수정 / 삭제 |
| `search` / `find` | 검색 (`searchSimilar`, `findMenuChunks`) |
| `build` | 조립 (`buildContext`, `buildVectorIndex`) |
| `is` / `has` | 불리언 반환 (`isLlmConfigured`, `isMenuMentioned`) |

## 2. 폴더 구조

```
BBQ_Clone_Coding/
├── app/
│   ├── main.py            # FastAPI 앱 생성 (createApp), 시작 시 임베딩, 정적 파일 제공
│   ├── api/
│   │   ├── router.py      # 라우터 모음
│   │   └── routes/        # 엔드포인트 (요청 받기 · 응답 반환만)
│   │       ├── health.py
│   │       ├── chat.py    # FAQ 고정 답변 · 직접 질문하기(RAG)
│   │       ├── inquiry.py # 1:1 문의하기
│   │       └── rag.py     # 임베딩 상태 · 재임베딩
│   ├── core/
│   │   ├── config.py      # 환경 변수 · 설정
│   │   └── swagger.py     # Swagger(API 문서) 설정
│   ├── schemas/           # 요청/응답 모델과 내부 데이터 구조
│   │   ├── chat.py
│   │   ├── inquiry.py
│   │   ├── document.py    # 임베딩 청크(DocumentChunk)
│   │   └── common.py      # 공통 스키마 (에러 응답 등)
│   └── services/          # 비즈니스 로직
│       ├── faq_service.py        # 1단계: FAQ 키워드 고정 답변
│       ├── rag_service.py        # 2단계: 문서 검색 + LLM 답변
│       ├── inquiry_service.py    # 3단계: 1:1 문의 (SQLite · 이미지 저장)
│       ├── embedding_service.py  # Hugging Face 임베딩 모델
│       ├── vector_store.py       # Chroma DB 저장 · 검색
│       ├── document_loader.py    # 문서(md · faq) → 청크 분할, 전체 청크 모으기
│       ├── menu_document.py      # menu.json → 메뉴 · 태그별 추천 청크
│       ├── menu_matcher.py       # 질문 속 메뉴 이름 찾기 (줄임말 포함)
│       ├── ingest_service.py     # 청크 임베딩 → Chroma 적재
│       └── llm_client.py         # OpenAI API 호출
├── frontend/              # 채팅 화면 (HTML · CSS · JS 모듈, 서버 루트 / 에서 제공)
│   ├── index.html
│   ├── css/style.css
│   └── js/                # app.js(시작) · chat.js · inquiry.js · api.js · dom.js
├── data/                  # 로컬 전용 데이터 (GitHub에 올리지 않음, docs/DATA.md 참고)
├── docs/                  # 프로젝트 문서 (컨벤션, 데이터 형식)
├── tests/                 # pytest 테스트 (fixtures/에 테스트용 데이터)
├── .env.example
├── requirements.txt
└── requirements-dev.txt
```

### 계층 규칙

- **routes**: 요청을 받아 service를 호출하고 결과를 반환합니다. 로직을 넣지 않습니다.
- **services**: 실제 로직을 담당합니다. 외부 API(LLM, Vector DB) 호출도 여기서 합니다.
- **schemas**: 입출력 데이터 형태만 정의합니다.
- 의존 방향은 `routes → services → schemas` 한 방향입니다. service가 route를 import하지 않습니다.
- 새 기능은 `schemas` → `services` → `routes` → `tests` 순서로 추가합니다.
- 외부 서비스(임베딩 모델, Chroma, OpenAI)는 각각 전용 모듈(`embedding_service`, `vector_store`, `llm_client`)로만 호출합니다.
  테스트에서는 이 모듈의 함수를 가짜 함수로 바꿔 네트워크 없이 검사합니다.

### 프런트엔드 규칙

- 변수·함수는 camelCase, 파일은 소문자(`chat.js`)로 작성하고 ES 모듈(`import`/`export`)을 사용합니다.
- API 호출은 `api.js`에만 둡니다.
- 사용자 입력이나 AI 답변은 `innerHTML`이 아닌 `textContent`로 넣습니다. (`dom.js`의 `createElement` 사용)
- 색상·간격은 `style.css`의 CSS 변수(`--color-brand` 등)를 사용합니다.

## 3. 코드 스타일

- 포매터·린터는 **Ruff**를 사용합니다. 한 줄은 최대 120자입니다.
  ```bash
  ruff format .
  ruff check . --fix
  ```
- 함수의 인자와 반환값에는 **타입 힌트**를 꼭 씁니다.
- import 순서: 표준 라이브러리 → 외부 패키지 → `app` 내부 모듈 (Ruff가 자동 정렬)
- 문자열은 큰따옴표(`"`)를 사용합니다.
- 주석과 docstring은 한국어로 작성합니다. 아직 구현하지 않은 부분은 `# TODO: 설명`으로 남깁니다.
- API 키 같은 비밀 값은 코드에 하드코딩하지 않고 `.env`에 둡니다. `.env`는 커밋하지 않습니다.
- `data/` 폴더(임베딩 문서, DB, 업로드 이미지)는 커밋하지 않습니다. 형식은 `docs/DATA.md`를 참고합니다.

## 4. API 규칙

- 모든 API는 `/api` 아래에 둡니다. (`/api/health`, `/api/chat/...`)
- URL은 소문자와 하이픈(`-`)을 사용하고, JSON 필드는 camelCase를 사용합니다.
- 요청·응답은 반드시 `schemas`의 Pydantic 모델로 정의합니다.
- 에러는 `HTTPException`과 알맞은 상태 코드로 반환합니다. (400 잘못된 요청, 404 없음, 413 파일 크기 초과, 502 LLM 호출 실패)

### Swagger 문서 작성 규칙

- 서버 실행 후 http://localhost:8000/docs 에서 확인합니다. (ReDoc: `/redoc`, 루트 `/`는 채팅 화면)
- 문서 공통 설정(제목, 설명, 태그, UI 옵션)은 `app/core/swagger.py`에서만 수정합니다.
- 엔드포인트마다 `summary`(한 줄 제목)와 docstring(상세 설명)을 작성합니다.
- 라우터는 `router.py`에서 `tags`를 지정하고, 새 태그는 `OPENAPI_TAGS`에 설명과 함께 추가합니다.
- 스키마 필드에는 `Field(description=..., examples=[...])`를 작성해 Swagger에서 예시 값이 보이게 합니다.
- 성공 외 응답은 `responses=`로 문서화합니다. (예: `POST /api/chat/ask`의 502)
- 운영 환경에서는 `.env`에 `SWAGGER_ENABLED=false`를 설정해 문서를 비공개로 합니다.

## 5. Git 컨벤션

### 브랜치 전략

- `main`: 항상 실행 가능한 상태로 유지합니다.
- 작업 브랜치는 `타입/이슈번호-작업내용` 형식으로 만듭니다.
  - 예: `chore/1-swagger`, `feature/3_Chat`, `chore/7-refactoring`
- 작업이 끝나면 PR을 올려 `main`에 병합합니다.

### 커밋 메시지

`타입: 작업 내용` 형식으로 작성합니다. (첫 커밋만 `chore/1: 프로젝트 초기 세팅`처럼 이슈 번호를 붙였습니다)

```
feat: 챗봇 기능 및 RAG 기반 답변 제공 기능 구현
chore: 리펙토링 및 리드미 파일 작성
fix: 반마리 옵션 가격 계산 오류 수정
```

| 타입 | 용도 |
| --- | --- |
| `feat` | 새 기능 (브랜치 이름은 `feature/`) |
| `fix` | 버그 수정 |
| `refactor` | 동작 변화 없는 코드 개선 |
| `style` | 포매팅, UI 스타일 |
| `docs` | 문서 수정 |
| `test` | 테스트 추가 · 수정 |
| `chore` | 설정, 패키지, 빌드 등 기타 작업 |
