"""테스트 공통 설정.

앱을 import 하기 전에 환경 변수를 바꿔서
- 임베딩 모델을 내려받지 않고 (EMBED_ON_STARTUP=false)
- 실제 데이터·DB 대신 임시 폴더와 테스트용 FAQ를 쓰며
- OpenAI 키가 있어도 호출하지 않도록 한다.
"""

import os
import tempfile
from pathlib import Path

TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix="bbq-chat-test-"))
FIXTURE_DIR = Path(__file__).parent / "fixtures"

os.environ.update(
    {
        "EMBED_ON_STARTUP": "false",
        "OPENAI_API_KEY": "",
        "FAQ_PATH": str(FIXTURE_DIR / "faq_sample.json"),
        "DOCS_PATH": str(FIXTURE_DIR / "docs"),
        "CHROMA_PATH": str(TEST_DATA_DIR / "chroma"),
        "DB_PATH": str(TEST_DATA_DIR / "test.db"),
        "UPLOAD_DIR": str(TEST_DATA_DIR / "uploads"),
    }
)
