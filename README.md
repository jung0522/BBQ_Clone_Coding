# BBQ AI 상담 챗봇

BBQ 앱의 '문의하기'를 **3단계 AI 상담 챗봇**으로 고도화한 데모입니다. 화면은 BBQ 앱을 참고한 클론 코딩입니다.

| 단계 | 기능 | 방식 |
| --- | --- | --- |
| 1단계 | FAQ 유형·키워드 버튼 → 고정 답변 | 키워드 기반 (`data/faq.json`) |
| 2단계 | 직접 질문하기 → 치킨 도메인 특화 답변 | RAG: Hugging Face 임베딩 + Chroma DB + OpenAI LLM |
| 3단계 | 문의하기 → 1:1 문의 (내역 · 글쓰기 · 사진 첨부) | SQLite 저장 |

- 챗봇 이름은 **황닭이**입니다.
- 웰컴 메시지에서 FAQ 유형 버튼, '직접 질문하기', '문의하기'를 고를 수 있습니다.
- AI가 답하기 어려운 질문(환불, 주문 내역 확인 등)에는 1:1 문의 버튼을 함께 보여 줍니다.

## 기술 스택

| 구분 | 사용 기술 |
| --- | --- |
| 백엔드 | Python 3.12, FastAPI, Uvicorn, Pydantic Settings |
| 임베딩 | Hugging Face `sentence-transformers` · `jhgan/ko-sroberta-multitask` (한국어, 768차원) |
| 벡터 DB | Chroma DB (로컬 파일, 코사인 유사도) |
| LLM | OpenAI API (기본 `gpt-4o-mini`) |
| 문의 저장 | SQLite, 업로드 이미지는 로컬 폴더 |
| 프런트엔드 | HTML · CSS · JavaScript(ES 모듈), 빌드 도구 없음 |
| 품질 | pytest, Ruff, Swagger(OpenAPI) |

## 시스템 아키텍처

```mermaid
flowchart LR
    User([사용자 브라우저]) -->|"/ (채팅 화면)"| Front[frontend<br/>HTML · CSS · JS]
    Front -->|"/api/*"| API[FastAPI routes]

    API --> FAQ[faq_service<br/>1단계 고정 답변]
    API --> RAG[rag_service<br/>2단계 RAG 답변]
    API --> INQ[inquiry_service<br/>3단계 1:1 문의]

    FAQ --> FaqJson[(data/faq.json)]
    RAG --> Matcher[menu_matcher<br/>메뉴 이름 검색]
    RAG --> Embed[embedding_service<br/>Hugging Face 모델]
    RAG --> Vector[vector_store]
    Matcher --> Vector
    Vector --> Chroma[(Chroma DB<br/>data/chroma)]
    RAG --> LLM[llm_client] --> OpenAI{{OpenAI API}}
    INQ --> SQLite[(SQLite<br/>data/bbq_chat.db)]
    INQ --> Uploads[(data/uploads)]

    subgraph Startup [서버 시작 시 임베딩]
        Docs[(data/docs<br/>*.md · menu.json<br/>+ faq.json)] --> Loader[document_loader<br/>menu_document]
        Loader --> Ingest[ingest_service] --> Embed2[embedding_service] --> Chroma
    end
```

### 2단계(RAG) 답변 흐름

1. **검색**: 질문에서 메뉴 이름을 먼저 찾고(`menu_matcher`, 예: "황올 반마리" → 황금올리브치킨™반마리), 질문을 임베딩해 Chroma DB에서 비슷한 문서를 찾습니다. 두 결과를 합칩니다.
2. **필터**: 유사도가 `RAG_MIN_SCORE`보다 낮은 문서는 버립니다. 남은 문서가 없으면 1:1 문의를 안내합니다.
3. **생성**: 찾은 문서와 대화 기록을 OpenAI에 보내 답변을 만듭니다. 프롬프트로 "문서에 있는 메뉴·가격만 사용"하도록 제한합니다.
4. **응답**: 답변, 근거 문서, 상담 연결 필요 여부(`needsInquiry`)를 돌려줍니다.

### 임베딩 데이터

| 파일 | 청크 단위 |
| --- | --- |
| `data/docs/*.md` | `## 소제목` 1개 = 청크 1개 (브랜드·주문·치킨 상식·콜라보 안내) |
| `data/docs/menu.json` | 메뉴 1개 = 청크 1개 (가격·옵션·원산지·알레르기·열량) + 태그별 추천 목록 (순살, 신메뉴, 리니지2M 등) |
| `data/faq.json` | FAQ 1개 = 청크 1개 |

- 서버를 켤 때 원본 파일과 모델의 지문(hash)을 비교해, **바뀐 경우에만** 다시 임베딩합니다.
- `data/` 폴더는 GitHub에 올리지 않습니다. 파일 형식은 [docs/DATA.md](docs/DATA.md)를 참고하세요.

## 폴더 구조

```
BBQ_Clone_Coding/
├── app/
│   ├── main.py          # 앱 생성, 시작 시 임베딩, 정적 파일 제공
│   ├── api/routes/      # health · chat · inquiry · rag 엔드포인트
│   ├── core/            # 설정(config) · Swagger
│   ├── schemas/         # 요청/응답 모델, 청크 구조
│   └── services/        # FAQ · RAG · 문의 · 임베딩 · 벡터 DB · LLM
├── frontend/            # 채팅 화면 (index.html, css, js)
├── data/                # 로컬 전용 데이터 (커밋 안 함)
├── docs/                # 코딩 컨벤션, 데이터 형식
└── tests/               # pytest (fixtures/에 테스트용 가짜 데이터)
```

자세한 설명은 [docs/CONVENTION.md](docs/CONVENTION.md#2-폴더-구조)에 있습니다.

## 코딩 컨벤션

전체 규칙은 [docs/CONVENTION.md](docs/CONVENTION.md)에 있습니다. 핵심만 정리하면 다음과 같습니다.

| 대상 | 규칙 | 예시 |
| --- | --- | --- |
| 변수 · 함수 | camelCase (함수는 동사로 시작) | `sessionId`, `answerQuestion()` |
| 클래스 · 모델 · Enum | PascalCase | `ChatRequest`, `InquiryType` |
| 상수 · 환경 변수 | UPPER_SNAKE_CASE | `MAX_HISTORY_MESSAGES`, `RAG_TOP_K` |
| 파일 · 폴더 | snake_case | `rag_service.py` |
| 테스트 함수 | `test` + camelCase | `testFaqAnswer()` |

- 계층은 `routes → services → schemas` 한 방향으로만 의존합니다. route에는 로직을 넣지 않습니다.
- 외부 서비스(임베딩 모델, Chroma, OpenAI)는 전용 모듈로만 호출해, 테스트에서 가짜 함수로 바꿀 수 있게 합니다.
- 포매터·린터는 Ruff(한 줄 120자), 타입 힌트는 필수, 주석은 한국어로 씁니다.
- 프런트엔드는 사용자 입력과 AI 답변을 `textContent`로만 넣습니다(XSS 방지).
- 브랜치는 `타입/이슈번호-작업내용`, 커밋은 `타입: 작업 내용` 형식입니다.
- `.env`(API 키)와 `data/`는 절대 커밋하지 않습니다.

## 실행 방법

Windows PowerShell 기준입니다. Python 3.12가 필요합니다.

### 1. 패키지 설치 (처음 한 번)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

### 2. 환경 변수 설정

```powershell
copy .env.example .env
```

`.env`를 열어 `OPENAI_API_KEY=` 뒤에 OpenAI API 키를 넣습니다.

- 키가 없어도 서버는 실행됩니다. 이때 '직접 질문하기'는 AI 답변 대신 검색된 문서를 보여 줍니다.
- 모델은 `LLM_MODEL`, 검색 문서 수는 `RAG_TOP_K`로 바꿀 수 있습니다.

### 3. 데이터 준비

`data/faq.json`과 `data/docs/` 아래 문서를 [docs/DATA.md](docs/DATA.md) 형식에 맞춰 넣습니다. 이 폴더는 저장소에 포함되어 있지 않습니다.

### 4. 서버 실행

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --reload-dir app --port 8000
```

- 처음 실행하면 임베딩 모델(약 440MB)을 내려받고 문서를 임베딩하느라 몇 분 걸립니다.
- `--reload-dir app`은 `data/`에 쓰이는 임베딩 파일 때문에 서버가 계속 재시작되는 것을 막습니다.
- `.env`나 `data/`를 바꿨다면 서버를 다시 켜야 반영됩니다. 서버를 켠 채로 다시 임베딩하려면 Swagger에서 `POST /api/rag/reindex`를 실행합니다.

| 주소 | 내용 |
| --- | --- |
| http://localhost:8000 | 챗봇 화면 |
| http://localhost:8000/docs | Swagger API 문서 |
| http://localhost:8000/api/rag/status | 임베딩 청크 수, API 키 인식 여부 |

### 5. 테스트 · 린트

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
```

테스트는 `tests/fixtures`의 가짜 데이터를 쓰고, 임베딩 모델과 OpenAI 호출은 가짜 함수로 바꿔 네트워크 없이 실행됩니다.

## API

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/api/health` | 서버 상태 |
| GET | `/api/chat/faqs` | FAQ 유형과 키워드 목록 |
| GET | `/api/chat/faqs/{faqId}` | FAQ 고정 답변 |
| POST | `/api/chat/ask` | 직접 질문하기 (RAG + LLM) |
| GET | `/api/inquiries/types` | 문의 유형 목록 |
| GET | `/api/inquiries?userKey=` | 내 문의 내역 |
| POST | `/api/inquiries` | 문의 등록 (multipart, 사진 첨부 가능) |
| GET | `/api/inquiries/{inquiryId}?userKey=` | 문의 상세 |
| GET | `/api/rag/status` | 임베딩·LLM 상태 |
| POST | `/api/rag/reindex` | 문서 다시 임베딩 |

## 참고

- 메뉴 가격·원산지·알레르기 정보는 2026년 12월 BBQ 공식 홈페이지 기준이며, 실제 매장과 다를 수 있습니다.
- 로그인 대신 브라우저마다 만든 키(`localStorage`)로 내 문의만 보이게 했습니다.
