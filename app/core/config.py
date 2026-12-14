"""환경 변수 기반 설정.

변수명은 camelCase, 환경 변수 이름은 UPPER_SNAKE_CASE로 매핑한다.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 앱
    appName: str = Field(default="BBQ AI Chatbot", validation_alias="APP_NAME")
    appVersion: str = Field(default="0.2.0", validation_alias="APP_VERSION")
    appEnv: str = Field(default="local", validation_alias="APP_ENV")
    apiPrefix: str = Field(default="/api", validation_alias="API_PREFIX")

    # Swagger(API 문서)
    swaggerEnabled: bool = Field(default=True, validation_alias="SWAGGER_ENABLED")
    docsUrl: str = Field(default="/docs", validation_alias="DOCS_URL")
    redocUrl: str = Field(default="/redoc", validation_alias="REDOC_URL")
    openapiUrl: str = Field(default="/openapi.json", validation_alias="OPENAPI_URL")

    # LLM (OpenAI)
    openaiApiKey: str = Field(default="", validation_alias="OPENAI_API_KEY")
    llmModel: str = Field(default="gpt-4o-mini", validation_alias="LLM_MODEL")
    llmTemperature: float = Field(default=0.2, validation_alias="LLM_TEMPERATURE")
    llmMaxTokens: int = Field(default=600, validation_alias="LLM_MAX_TOKENS")

    # 임베딩 (Hugging Face)
    embeddingModelName: str = Field(default="jhgan/ko-sroberta-multitask", validation_alias="EMBEDDING_MODEL")
    embedOnStartup: bool = Field(default=True, validation_alias="EMBED_ON_STARTUP")

    # RAG / Chroma DB
    faqPath: str = Field(default="./data/faq.json", validation_alias="FAQ_PATH")
    docsPath: str = Field(default="./data/docs", validation_alias="DOCS_PATH")
    chromaPath: str = Field(default="./data/chroma", validation_alias="CHROMA_PATH")
    chromaCollection: str = Field(default="bbq_docs", validation_alias="CHROMA_COLLECTION")
    ragTopK: int = Field(default=4, validation_alias="RAG_TOP_K")
    ragMinScore: float = Field(default=0.3, validation_alias="RAG_MIN_SCORE")

    # 문의하기
    dbPath: str = Field(default="./data/bbq_chat.db", validation_alias="DB_PATH")
    uploadDir: str = Field(default="./data/uploads", validation_alias="UPLOAD_DIR")
    maxUploadMb: int = Field(default=5, validation_alias="MAX_UPLOAD_MB")


@lru_cache
def getSettings() -> Settings:
    return Settings()


settings = getSettings()
