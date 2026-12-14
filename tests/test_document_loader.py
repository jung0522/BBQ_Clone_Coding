from app.services import document_loader, menu_document, menu_matcher


def testLoadAllChunksFromFixtures() -> None:
    chunks = document_loader.loadAllChunks()
    chunkIds = [chunk.chunkId for chunk in chunks]

    # 마크다운 2섹션 + 메뉴 2개 + 부위 옵션 1개 + 태그 추천 2개(메뉴 없는 태그는 제외) + FAQ 1개
    assert chunkIds == [
        "sample_guide-0",
        "sample_guide-1",
        "menu-0",
        "menu-1",
        "menu-part-options",
        "menu-guide-후라이드",
        "menu-guide-순살",
        "faq-delivery-01",
    ]


def testMenuChunkContainsFacts() -> None:
    menuChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-0")

    assert "테스트치킨" in menuChunk.text
    assert "20,000원" in menuChunk.text
    assert "알레르기 유발 성분: 밀, 대두" in menuChunk.text
    assert "행사·혜택: 테스트 굿즈 증정" in menuChunk.text


def testMenuChunkMarksMissingAllergy() -> None:
    menuChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-1")

    assert f"알레르기 유발 성분: {menu_document.ALLERGY_UNKNOWN}" in menuChunk.text


def testTagGuideChunkListsMatchingMenus() -> None:
    guideChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-guide-후라이드")

    assert guideChunk.text.startswith("[메뉴 추천 - 후라이드 메뉴]")
    assert "- 테스트치킨: 20,000원" in guideChunk.text
    assert "테스트볼" not in guideChunk.text


def testMarkdownChunkKeepsHeading() -> None:
    firstChunk = document_loader.loadAllChunks()[0]

    assert firstChunk.text.startswith("[테스트 안내 문서 - 첫 번째 섹션]")
    assert firstChunk.title == "테스트 안내 문서"


def testMenuChunkListsOrderOptions() -> None:
    menuChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-0")

    assert "주문 옵션(부분육 선택): 한마리, 순살 변경(+2,000원, 합계 22,000원)" in menuChunk.text


def testGuideIncludesMenusWithHighlightOption() -> None:
    guideChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-guide-순살")

    assert "- 테스트치킨: 20,000원 (순살 변경 +2,000원 → 22,000원)" in guideChunk.text


def testIsMenuMentionedHandlesShortNames() -> None:
    menuKey = menu_matcher.normalizeMenuName("황금올리브치킨™반마리")

    assert menu_matcher.isMenuMentioned(menuKey, menu_matcher.normalizeMenuName("황금올리브 반마리 얼마야?"))
    assert menu_matcher.isMenuMentioned(menuKey, menu_matcher.normalizeMenuName("황올 반마리 순살 돼?"))
    assert not menu_matcher.isMenuMentioned(menuKey, menu_matcher.normalizeMenuName("양념 반마리 얼마야?"))
    assert not menu_matcher.isMenuMentioned("치킨무", "치킨추천해줘")
