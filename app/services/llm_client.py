"""OpenAI LLM API 연결."""

from functools import lru_cache
from typing import TYPE_CHECKING

from app.core.config import settings

if TYPE_CHECKING:
    from openai import OpenAI


class LlmNotConfiguredError(RuntimeError):
    """OPENAI_API_KEY가 설정되지 않았을 때."""


def isLlmConfigured() -> bool:
    return bool(settings.openaiApiKey.strip())


@lru_cache
def getOpenAiClient() -> "OpenAI":
    from openai import OpenAI

    return OpenAI(api_key=settings.openaiApiKey, timeout=30)


def describeError(error: Exception) -> str:
    """OpenAI 오류를 사용자에게 보여 줄 안내 문구로 바꾼다."""
    import openai

    if isinstance(error, openai.AuthenticationError):
        return "OpenAI API 키가 올바르지 않아요. .env의 OPENAI_API_KEY를 확인해 주세요."
    if isinstance(error, openai.RateLimitError):
        message = str(error).lower()
        if "credit" in message or "quota" in message:
            return "OpenAI 계정의 크레딧(사용 한도)이 부족해 AI 답변을 할 수 없어요. 결제 설정을 확인해 주세요."
        return "요청이 많아 잠시 AI 답변이 어려워요. 잠시 후 다시 시도해 주세요."
    if isinstance(error, openai.NotFoundError):
        return f"OpenAI 모델 '{settings.llmModel}'을(를) 사용할 수 없어요. .env의 LLM_MODEL을 확인해 주세요."
    if isinstance(error, openai.APIConnectionError):
        return "OpenAI 서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요."
    return "AI 답변을 가져오지 못했어요. 잠시 후 다시 시도해 주세요."


def generateAnswer(systemPrompt: str, messages: list[dict[str, str]]) -> str:
    """system 프롬프트와 대화 메시지로 답변을 생성한다.

    messages 예: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
    """
    if not isLlmConfigured():
        raise LlmNotConfiguredError("OPENAI_API_KEY가 설정되지 않았습니다.")

    response = getOpenAiClient().chat.completions.create(
        model=settings.llmModel,
        messages=[{"role": "system", "content": systemPrompt}, *messages],
        temperature=settings.llmTemperature,
        max_completion_tokens=settings.llmMaxTokens,
    )
    return (response.choices[0].message.content or "").strip()
