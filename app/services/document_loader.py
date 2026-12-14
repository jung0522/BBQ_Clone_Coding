"""임베딩할 문서를 읽어 검색 단위(청크)로 나눈다.

- data/docs/*.md : '## 소제목' 단위로 나눈다.
- data/docs/menu.json : 메뉴 1개당 1청크 + 부위 변경 옵션 1청크
- data/faq.json : FAQ 1개당 1청크
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.core.config import settings


@dataclass
class DocumentChunk:
    chunkId: str
    text: str
    source: str
    title: str
    menuKey: str = ""  # 메뉴 청크만: 메뉴 이름 검색용 키 (normalizeMenuName 결과)


def normalizeMenuName(text: str) -> str:
    """공백·기호를 지워 메뉴 이름을 비교하기 쉽게 만든다. 예) '[황.양.반] 황올 반+양념 반' → '황양반황올반양념반'"""
    return re.sub(r"[^0-9a-zA-Z가-힣]", "", text).lower()


def loadAllChunks() -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    docsDir = Path(settings.docsPath)

    if docsDir.exists():
        for markdownPath in sorted(docsDir.glob("*.md")):
            chunks.extend(splitMarkdown(markdownPath))
        menuPath = docsDir / "menu.json"
        if menuPath.exists():
            chunks.extend(splitMenuJson(menuPath))

    faqPath = Path(settings.faqPath)
    if faqPath.exists():
        chunks.extend(splitFaqJson(faqPath))

    return chunks


def listSourceFiles() -> list[Path]:
    """인덱스가 최신인지 판단할 때 쓰는 원본 파일 목록."""
    docsDir = Path(settings.docsPath)
    files = sorted(docsDir.glob("*.md")) + sorted(docsDir.glob("*.json")) if docsDir.exists() else []
    faqPath = Path(settings.faqPath)
    if faqPath.exists():
        files.append(faqPath)
    return files


def splitMarkdown(markdownPath: Path) -> list[DocumentChunk]:
    content = markdownPath.read_text(encoding="utf-8")
    titleMatch = re.search(r"^# (.+)$", content, flags=re.MULTILINE)
    docTitle = titleMatch.group(1).strip() if titleMatch else markdownPath.stem

    chunks: list[DocumentChunk] = []
    for index, section in enumerate(re.split(r"^## ", content, flags=re.MULTILINE)[1:]):
        heading, _, body = section.partition("\n")
        body = body.strip()
        if not body:
            continue
        chunks.append(
            DocumentChunk(
                chunkId=f"{markdownPath.stem}-{index}",
                text=f"[{docTitle} - {heading.strip()}]\n{body}",
                source=markdownPath.name,
                title=docTitle,
            )
        )
    return chunks


def formatPrice(price: Any) -> str:
    return f"{price:,}원" if isinstance(price, int) else "가격 정보 없음"


def splitMenuJson(menuPath: Path) -> list[DocumentChunk]:
    data = json.loads(menuPath.read_text(encoding="utf-8"))
    note = data.get("note", "")
    chunks: list[DocumentChunk] = []

    for index, menu in enumerate(data.get("menus", [])):
        lines = [
            f"[메뉴 정보] {menu['name']} ({menu.get('category', '')})",
            f"가격: {formatPrice(menu.get('price'))}",
        ]
        if menu.get("weight"):
            lines.append(f"조리 전 중량: {menu['weight']}")
        if menu.get("feature"):
            lines.append(f"특징: {menu['feature']}")
        if menu.get("tags"):
            lines.append(f"키워드: {', '.join(menu['tags'])}")
        lines.append(f"원산지: {menu.get('origin') or '정보 없음'}")
        lines.append(f"알레르기 유발 성분: {menu.get('allergy') or '정보 없음'}")
        if menu.get("calorie") is not None:
            lines.append(f"열량: 100g당 {menu['calorie']}kcal")
        if note:
            lines.append(f"참고: {note}")

        chunks.append(
            DocumentChunk(
                chunkId=f"menu-{index}",
                text="\n".join(lines),
                source=menuPath.name,
                title="메뉴 정보",
                menuKey=normalizeMenuName(menu["name"]),
            )
        )

    partOptions = data.get("partOptions")
    if partOptions:
        optionText = ", ".join(f"{option['name']} +{option['addPrice']:,}원" for option in partOptions["options"])
        chunks.append(
            DocumentChunk(
                chunkId="menu-part-options",
                text=f"[부위 변경 옵션] {partOptions['menu']} 주문 시 부위 변경 가능: {optionText}",
                source=menuPath.name,
                title="메뉴 정보",
            )
        )
    return chunks


def splitFaqJson(faqPath: Path) -> list[DocumentChunk]:
    data = json.loads(faqPath.read_text(encoding="utf-8"))
    chunks: list[DocumentChunk] = []
    for category in data.get("categories", []):
        for item in category.get("items", []):
            chunks.append(
                DocumentChunk(
                    chunkId=f"faq-{item['faqId']}",
                    text=f"[자주 묻는 질문 - {category['name']}]\nQ. {item['question']}\nA. {item['answer']}",
                    source=faqPath.name,
                    title="자주 묻는 질문",
                )
            )
    return chunks
