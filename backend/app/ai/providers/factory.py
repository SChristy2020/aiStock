from app.ai.providers.base import BaseChatProvider
from app.ai.providers.fallback_provider import FallbackChatProvider
from app.ai.providers.mock_provider import MockChatProvider
from app.ai.providers.openai_provider import OpenAIChatProvider
from app.config import get_ai_settings


def build_chat_provider() -> BaseChatProvider:
    settings = get_ai_settings()
    if settings.provider == "mock":
        return MockChatProvider()
    if settings.provider == "openai":
        return OpenAIChatProvider(settings)
    return MockChatProvider()


def build_fallback_provider() -> BaseChatProvider:
    settings = get_ai_settings()
    if settings.fallback_mode == "mock":
        return MockChatProvider()
    return FallbackChatProvider()
