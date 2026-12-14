"""1:1 문의하기 (기존 BBQ 앱 '문의사항' 기능).

- 문의 저장: SQLite (data/bbq_chat.db)
- 첨부 이미지: data/uploads 폴더 (/uploads 경로로 제공)
- 로그인 대신 브라우저마다 만든 userKey로 내 문의만 조회한다.
"""

import sqlite3
import uuid
from contextlib import closing
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.inquiry import InquiryDetail, InquiryStatus, InquirySummary, InquiryType

ALLOWED_IMAGE_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
UPLOAD_URL_PREFIX = "/uploads"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS inquiries (
    inquiryId   INTEGER PRIMARY KEY AUTOINCREMENT,
    userKey     TEXT NOT NULL,
    inquiryType TEXT NOT NULL,
    title       TEXT NOT NULL,
    content     TEXT NOT NULL,
    imageName   TEXT,
    status      TEXT NOT NULL,
    answer      TEXT,
    createdAt   TEXT NOT NULL
)
"""


def getConnection() -> sqlite3.Connection:
    dbPath = Path(settings.dbPath)
    dbPath.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(dbPath)
    connection.row_factory = sqlite3.Row
    return connection


def initDatabase() -> None:
    with closing(getConnection()) as connection, connection:
        connection.execute(CREATE_TABLE_SQL)


def toImageUrl(imageName: str | None) -> str | None:
    return f"{UPLOAD_URL_PREFIX}/{imageName}" if imageName else None


def toSummary(row: sqlite3.Row) -> InquirySummary:
    return InquirySummary(
        inquiryId=row["inquiryId"],
        inquiryType=InquiryType(row["inquiryType"]),
        title=row["title"],
        status=InquiryStatus(row["status"]),
        hasImage=row["imageName"] is not None,
        createdAt=row["createdAt"],
    )


def toDetail(row: sqlite3.Row) -> InquiryDetail:
    return InquiryDetail(
        **toSummary(row).model_dump(),
        content=row["content"],
        imageUrl=toImageUrl(row["imageName"]),
        answer=row["answer"],
    )


async def saveImage(image: UploadFile) -> str:
    extension = ALLOWED_IMAGE_TYPES.get(image.content_type or "")
    if extension is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="이미지는 JPG, PNG, WEBP, GIF 파일만 첨부할 수 있어요."
        )

    maxBytes = settings.maxUploadMb * 1024 * 1024
    imageBytes = await image.read(maxBytes + 1)
    if len(imageBytes) > maxBytes:
        raise HTTPException(
            status_code=413,  # Content Too Large
            detail=f"이미지는 {settings.maxUploadMb}MB 이하만 첨부할 수 있어요.",
        )

    uploadDir = Path(settings.uploadDir)
    uploadDir.mkdir(parents=True, exist_ok=True)
    imageName = f"{uuid.uuid4().hex}{extension}"
    (uploadDir / imageName).write_bytes(imageBytes)
    return imageName


async def createInquiry(
    userKey: str, inquiryType: InquiryType, title: str, content: str, image: UploadFile | None
) -> InquiryDetail:
    imageName = await saveImage(image) if image is not None and image.filename else None
    createdAt = datetime.now().isoformat(timespec="seconds")

    initDatabase()
    with closing(getConnection()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO inquiries (userKey, inquiryType, title, content, imageName, status, createdAt) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (userKey, inquiryType.value, title, content, imageName, InquiryStatus.WAITING.value, createdAt),
        )
        inquiryId = cursor.lastrowid

    return getInquiry(inquiryId, userKey)


def listInquiries(userKey: str) -> list[InquirySummary]:
    initDatabase()
    with closing(getConnection()) as connection:
        rows = connection.execute(
            "SELECT * FROM inquiries WHERE userKey = ? ORDER BY inquiryId DESC", (userKey,)
        ).fetchall()
    return [toSummary(row) for row in rows]


def getInquiry(inquiryId: int | None, userKey: str) -> InquiryDetail:
    initDatabase()
    with closing(getConnection()) as connection:
        row = connection.execute(
            "SELECT * FROM inquiries WHERE inquiryId = ? AND userKey = ?", (inquiryId, userKey)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="문의를 찾을 수 없습니다.")
    return toDetail(row)
