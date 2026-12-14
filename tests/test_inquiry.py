from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

USER_KEY = "testuser0001"
OTHER_USER_KEY = "otheruser0001"
# 1x1 투명 PNG
PNG_BYTES = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d49444154789c63000100000500010d0a2db40000000049454e44ae426082"
)


def createInquiry(**overrides: object) -> dict:
    formData = {"userKey": USER_KEY, "inquiryType": "배달", "title": "배달이 늦어요", "content": "1시간째 안 와요"}
    formData.update(overrides)
    response = client.post("/api/inquiries", data=formData)
    assert response.status_code == 201, response.text
    return response.json()


def testInquiryTypesForDropdown() -> None:
    values = [item["value"] for item in client.get("/api/inquiries/types").json()]

    assert "배달" in values
    assert "기타" in values


def testCreateAndListInquiry() -> None:
    created = createInquiry(title="목록 테스트")

    assert created["status"] == "답변대기"
    assert created["imageUrl"] is None

    inquiries = client.get("/api/inquiries", params={"userKey": USER_KEY}).json()
    assert inquiries[0]["inquiryId"] == created["inquiryId"]
    assert inquiries[0]["title"] == "목록 테스트"


def testOtherUserCannotReadInquiry() -> None:
    created = createInquiry()

    response = client.get(f"/api/inquiries/{created['inquiryId']}", params={"userKey": OTHER_USER_KEY})

    assert response.status_code == 404


def testCreateInquiryWithImage() -> None:
    response = client.post(
        "/api/inquiries",
        data={"userKey": USER_KEY, "inquiryType": "제품·품질", "title": "사진 첨부", "content": "사진 확인 부탁드려요"},
        files={"image": ("photo.png", PNG_BYTES, "image/png")},
    )

    assert response.status_code == 201
    imageUrl = response.json()["imageUrl"]
    assert imageUrl.startswith("/uploads/")
    assert client.get(imageUrl).content == PNG_BYTES


def testRejectNonImageFile() -> None:
    response = client.post(
        "/api/inquiries",
        data={"userKey": USER_KEY, "inquiryType": "기타", "title": "파일", "content": "텍스트 파일"},
        files={"image": ("note.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 400


def testRejectUnknownInquiryType() -> None:
    response = client.post(
        "/api/inquiries", data={"userKey": USER_KEY, "inquiryType": "없는유형", "title": "a", "content": "b"}
    )

    assert response.status_code == 422
