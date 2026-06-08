from app.ai.providers.base import BaseChatProvider
from app.ai.types import PromptPayload, ProviderOutput
from app.schemas.common import StructuredSection


class MockChatProvider(BaseChatProvider):
    def generate(self, payload: PromptPayload) -> ProviderOutput:
        sections = [
            StructuredSection(
                title=title,
                content=f"根據目前的 {payload.intent.label} 流程，系統已整理相關上下文，可在下一步串接真實 LLM 與站內資料服務。",
            )
            for title in payload.sections
        ]
        answer = (
            f"這是一個以 {payload.intent.label} 為主的 mock 回答。"
            "目前已經走過 intent router、context builder、prompt composer 與 provider 抽象層，並帶入 schema 化的站內 mock data，"
            "後續可直接替換為真實模型供應商。"
        )
        return ProviderOutput(answer=answer, sections=sections, follow_ups=payload.follow_ups)
