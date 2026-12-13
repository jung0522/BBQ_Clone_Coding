# BBQ AI 상담 챗봇

BBQ앱 '문의하기'를 고도화하는 **단계형 AI 상담 챗봇** 데모입니다.

1. **FAQ 키워드 선택 → 즉시 답변**: 정해진 키워드 기반으로 빠르게 응답
2. **해결이 안 되면 → 자연어 질문**: LLM이 문서를 근거로 답변 (RAG)
3. **계속 미해결 → 상담원 연결**: 대화 내용을 그대로 상담원에게 전달

## 기술 스택

Python · FastAPI · LLM API · RAG · Vector DB

## 실행 방법

Python 3.11 이상이 필요합니다.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env

uvicorn app.main:app --reload
```

- API 문서(Swagger): http://localhost:8000/docs
- 상태 확인: http://localhost:8000/api/health

## 테스트

```bash
pytest
```

## API

| 메서드 | 경로 | 설명 | 상태 |
| --- | --- | --- | --- |
| GET | `/api/health` | 서버 상태 확인 | 완료 |
| GET | `/api/chat/faqs` | 1단계: FAQ 키워드 목록 | 샘플 데이터 |
| POST | `/api/chat/ask` | 2단계: RAG 답변 | 예정 |
| POST | `/api/chat/handoff` | 3단계: 상담원 연결 | 예정 |

## 문서

- [코딩 컨벤션](docs/CONVENTION.md)
