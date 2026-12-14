"""1단계: FAQ 키워드 기반 고정 답변."""

import json
from functools import lru_cache
from pathlib import Path

from fastapi import HTTPException, status

from app.core.config import settings
from app.schemas.chat import FaqCategory, FaqItem


@lru_cache
def loadFaqCategories() -> tuple[FaqCategory, ...]:
    faqPath = Path(settings.faqPath)
    if not faqPath.exists():
        return ()
    data = json.loads(faqPath.read_text(encoding="utf-8"))
    return tuple(FaqCategory(**category) for category in data.get("categories", []))


def getFaqCategories() -> list[FaqCategory]:
    return list(loadFaqCategories())


def getFaqItem(faqId: str) -> FaqItem:
    for category in loadFaqCategories():
        for item in category.items:
            if item.faqId == faqId:
                return item
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 FAQ를 찾을 수 없습니다.")
