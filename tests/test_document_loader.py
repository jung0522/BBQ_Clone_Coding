from app.services import document_loader


def testLoadAllChunksFromFixtures() -> None:
    chunks = document_loader.loadAllChunks()
    chunkIds = [chunk.chunkId for chunk in chunks]

    # 마크다운 2섹션 + 메뉴 1개 + 부위 옵션 1개 + FAQ 1개
    assert chunkIds == ["sample_guide-0", "sample_guide-1", "menu-0", "menu-part-options", "faq-delivery-01"]


def testMenuChunkContainsFacts() -> None:
    menuChunk = next(chunk for chunk in document_loader.loadAllChunks() if chunk.chunkId == "menu-0")

    assert "테스트치킨" in menuChunk.text
    assert "20,000원" in menuChunk.text
    assert "알레르기 유발 성분: 밀, 대두" in menuChunk.text


def testMarkdownChunkKeepsHeading() -> None:
    firstChunk = document_loader.loadAllChunks()[0]

    assert firstChunk.text.startswith("[테스트 안내 문서 - 첫 번째 섹션]")
    assert firstChunk.title == "테스트 안내 문서"
