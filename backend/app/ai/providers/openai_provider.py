from app.ai.providers.mock_provider import MockChatProvider
from app.ai.types import PromptPayload, ProviderOutput


class OpenAIChatProvider(MockChatProvider):
    def generate(self, payload: PromptPayload) -> ProviderOutput:
        return super().generate(payload)
