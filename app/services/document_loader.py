"""임베딩할 문서를 읽어 검색 단위(청크)로 나눈다.

- data/docs/*.md : '## 소제목' 단위로 나눈다.
- data/docs/menu.json : menu_document 참고
- data/faq.json : FAQ 1개당 1청크
"""

import json
import re
from pathlib import Path

from app.core.config import settings
from app.schemas.document import DocumentChunk
from app.services.menu_document import splitMenuJson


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
