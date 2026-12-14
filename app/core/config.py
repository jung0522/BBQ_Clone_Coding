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
    appVersion: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    appEnv: str = Field(default="local", validation_alias="APP_ENV")
    apiPrefix: str = Field(default="/api", validation_alias="API_PREFIX")

    # Swagger(API 문서)
    swaggerEnabled: bool = Field(default=True, validation_alias="SWAGGER_ENABLED")
    docsUrl: str = Field(default="/docs", validation_alias="DOCS_URL")
    redocUrl: str = Field(default="/redoc", validation_alias="REDOC_URL")
    openapiUrl: str = Field(default="/openapi.json", validation_alias="OPENAPI_URL")

    # LLM
    llmApiKey: str = Field(default="", validation_alias="LLM_API_KEY")
    llmModel: str = Field(default="", validation_alias="LLM_MODEL")

    # RAG / Vector DB
    vectorDbPath: str = Field(default="./data/vector_db", validation_alias="VECTOR_DB_PATH")
    docsPath: str = Field(default="./data/docs", validation_alias="DOCS_PATH")
    ragTopK: int = Field(default=3, validation_alias="RAG_TOP_K")


@lru_cache
def getSettings() -> Settings:
    return Settings()


settings = getSettings()
