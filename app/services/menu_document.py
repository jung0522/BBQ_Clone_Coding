"""data/docs/menu.json → 검색 청크.

- 메뉴 1개당 청크 1개 (가격·중량·옵션·원산지·알레르기·열량)
- partOptions가 있으면 부위 변경 옵션 청크 1개
- tagGuides의 태그(순살, 신메뉴 등)마다 해당 메뉴 목록 청크 1개
"""

import json
from pathlib import Path
from typing import Any

from app.schemas.document import DocumentChunk
from app.services.menu_matcher import normalizeMenuName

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
