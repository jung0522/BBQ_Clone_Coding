# 데이터 폴더 안내

`data/` 폴더의 파일은 **GitHub에 올리지 않습니다.** (`.gitignore`의 `/data/*`)
임베딩할 원본 문서, FAQ, Chroma DB, 문의 DB, 첨부 이미지가 모두 여기에 생깁니다.

```
data/
├── faq.json          # 1단계 FAQ 유형·키워드·고정 답변 (직접 작성)
├── docs/             # 2단계 RAG에 쓰는 원본 문서 (직접 작성)
│   ├── *.md          # '## 소제목' 단위로 잘라서 임베딩
│   └── menu.json     # 메뉴 1개 = 청크 1개 + 태그별 추천 목록 청크
├── chroma/           # Chroma DB (서버 시작 시 자동 생성)
├── bbq_chat.db       # 1:1 문의 SQLite DB (자동 생성)
└── uploads/          # 문의 첨부 이미지 (자동 생성)
```

## faq.json

```json
{
  "categories": [
    {
      "categoryId": "delivery",
      "name": "배달 문의",
      "icon": "🛵",
      "items": [
        { "faqId": "delivery-01", "keyword": "배달 지연", "question": "배달이 늦어요.", "answer": "고정 답변" }
      ]
    }
  ]
}
```

- `categories`가 웰컴 메시지의 FAQ 유형 버튼, `items`가 유형을 눌렀을 때 나오는 키워드 버튼이 됩니다.
- FAQ도 RAG 검색 대상에 함께 들어갑니다.

## docs/*.md

```markdown
# 문서 제목

## 소제목
본문 내용 ...
```

- `# 제목`은 출처 이름으로, `## 소제목`마다 하나의 검색 단위(청크)가 됩니다.

## docs/menu.json

```json
{
  "note": "가격은 매장마다 다를 수 있음",
  "menus": [
    {
      "category": "치킨", "name": "메뉴 이름", "price": 23000, "weight": "10호(951~1050g) 이상",
      "origin": "닭고기 국내산", "calorie": 253, "allergy": "밀, 대두, 닭고기",
      "feature": "직접 요약한 메뉴 특징", "event": "판매 기간·증정 혜택 (선택)", "tags": ["후라이드", "안매운"]
    }
  ],
  "partOptions": { "menu": "메뉴 이름", "options": [{ "name": "순살 변경", "addPrice": 2000 }] },
  "tagGuides": [
    { "tag": "순살", "title": "순살·뼈 없는 메뉴", "description": "목록 앞에 붙일 안내 문장" }
  ]
}
```

- `allergy`가 비어 있으면 "홈페이지에 표기되지 않음(주문 전 매장 확인 필요)"으로 임베딩합니다.
- `tagGuides`의 태그마다 그 태그가 붙은 메뉴(이름·가격·특징) 목록이 청크 1개로 만들어집니다.
  "순살 메뉴 추천해 줘", "신메뉴 뭐 있어?"처럼 메뉴 이름 없이 조건으로 묻는 질문에 쓰입니다.

## 다시 임베딩하기

- 서버를 시작할 때 원본 파일과 임베딩 모델의 지문(hash)을 비교해 **바뀐 경우에만** 다시 임베딩합니다.
- 서버를 켠 채로 다시 임베딩하려면 Swagger에서 `POST /api/rag/reindex`를 실행합니다.
