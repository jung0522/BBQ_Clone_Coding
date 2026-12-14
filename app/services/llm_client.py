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
