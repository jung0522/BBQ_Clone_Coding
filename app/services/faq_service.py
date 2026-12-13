"""1단계: FAQ 키워드 기반 즉시 답변."""

from app.schemas.chat import FaqItem

# TODO: data/faq.json 등에서 FAQ 데이터를 불러오도록 구현
SAMPLE_FAQS: list[FaqItem] = [
    FaqItem(
        faqId="faq-001",
        keyword="영업시간",
        question="매장 영업시간이 어떻게 되나요?",
        answer="매장마다 다릅니다. BBQ앱의 매장 찾기에서 확인해 주세요.",
    ),
]


def getFaqList() -> list[FaqItem]:
    return SAMPLE_FAQS
