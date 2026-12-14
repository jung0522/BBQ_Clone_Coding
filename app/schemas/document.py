"""임베딩 단위(청크) 데이터 구조."""

from dataclasses import dataclass


@dataclass
class DocumentChunk:
    chunkId: str
    text: str
    source: str
    title: str
    menuKey: str = ""  # 메뉴 청크만: 메뉴 이름 검색용 키 (menu_matcher.normalizeMenuName 결과)
