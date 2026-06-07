from abc import ABC, abstractmethod

from app.ai.types import PromptPayload, ProviderOutput


class BaseChatProvider(ABC):
    @abstractmethod
    def generate(self, payload: PromptPayload) -> ProviderOutput:
        raise NotImplementedError
