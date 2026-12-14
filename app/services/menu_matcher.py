"""질문에 들어 있는 메뉴 이름 찾기 (키워드 매칭).

임베딩 검색은 '뿜치킹'처럼 고유한 메뉴 이름을 놓칠 수 있어, 이름을 직접 비교하는 검색을 함께 쓴다.
"""

import re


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
