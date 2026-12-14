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


MENU_ALIASES = {"황올": "황금올리브"}  # 고객이 자주 쓰는 줄임말 → 메뉴 이름


def isMenuMentioned(menuKey: str, normalizedQuestion: str) -> bool:
    """정규화된 질문에 메뉴 이름이 들어 있는지 본다. '황금올리브 반마리'처럼 '치킨'을 빼고 말해도 찾는다."""
    question = normalizedQuestion
    for alias, fullName in MENU_ALIASES.items():
        question = question.replace(alias, fullName)
    candidates = {menuKey, menuKey.replace("치킨", "")}
    return any(len(candidate) >= 2 and candidate in question for candidate in candidates)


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


ALLERGY_UNKNOWN = "홈페이지에 표기되지 않음(주문 전 매장 확인 필요)"


def formatPrice(price: Any) -> str:
    return f"{price:,}원" if isinstance(price, int) else "가격 정보 없음"


def formatOptions(options: list[dict[str, Any]], basePrice: Any = None) -> str:
    """옵션 목록을 문장으로 만든다. 기본 가격이 있으면 합계도 적어 LLM이 계산하지 않게 한다."""
    parts = []
    for option in options:
        addPrice = option.get("addPrice") or 0
        if not addPrice:
            parts.append(option["name"])
        elif isinstance(basePrice, int):
            parts.append(f"{option['name']}(+{addPrice:,}원, 합계 {basePrice + addPrice:,}원)")
        else:
            parts.append(f"{option['name']}(+{addPrice:,}원)")
    return ", ".join(parts)


def findOptionPrice(menu: dict[str, Any], optionName: str) -> int | None:
    for group in menu.get("options", []):
        for option in group["options"]:
            if option["name"] == optionName:
                return option.get("addPrice", 0)
    return None


def formatGuideLine(menu: dict[str, Any], highlightOption: str = "") -> str:
    line = f"- {menu['name']}: {formatPrice(menu.get('price'))}"
    addPrice = findOptionPrice(menu, highlightOption) if highlightOption else None
    if addPrice is not None and isinstance(menu.get("price"), int):
        line += f" ({highlightOption} +{addPrice:,}원 → {menu['price'] + addPrice:,}원)"
    return f"{line}, {menu.get('feature', '')}"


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
        if menu.get("event"):
            lines.append(f"행사·혜택: {menu['event']}")
        for group in menu.get("options", []):
            lines.append(f"주문 옵션({group['title']}): {formatOptions(group['options'], menu.get('price'))}")
        if menu.get("tags"):
            lines.append(f"키워드: {', '.join(menu['tags'])}")
        lines.append(f"원산지: {menu.get('origin') or '정보 없음'}")
        lines.append(f"알레르기 유발 성분: {menu.get('allergy') or ALLERGY_UNKNOWN}")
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

    chunks.extend(buildTagGuideChunks(data, menuPath.name))
    return chunks


def buildTagGuideChunks(data: dict[str, Any], sourceName: str) -> list[DocumentChunk]:
    """tagGuides에 정의된 키워드(순살, 신메뉴 등)별로 해당 메뉴 목록 청크를 만든다.

    "순살 메뉴 추천해 줘"처럼 메뉴 이름 없이 조건으로 묻는 질문에 후보 메뉴를 한 번에 찾기 위함이다.
    """
    chunks: list[DocumentChunk] = []
    menus = data.get("menus", [])
    for guide in data.get("tagGuides", []):
        highlightOption = guide.get("highlightOption", "")
        matched = [
            menu
            for menu in menus
            if guide["tag"] in menu.get("tags", [])
            or (highlightOption and findOptionPrice(menu, highlightOption) is not None)
        ]
        if not matched:
            continue
        lines = [f"[메뉴 추천 - {guide['title']}]"]
        if guide.get("description"):
            lines.append(guide["description"])
        lines.extend(formatGuideLine(menu, highlightOption) for menu in matched)
        chunks.append(
            DocumentChunk(
                chunkId=f"menu-guide-{guide['tag']}",
                text="\n".join(lines),
                source=sourceName,
                title="메뉴 추천",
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
