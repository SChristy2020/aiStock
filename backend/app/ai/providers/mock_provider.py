from app.ai.providers.base import BaseChatProvider
from app.ai.types import PromptPayload, ProviderOutput
from app.schemas.common import StructuredSection


class MockChatProvider(BaseChatProvider):
    def generate(self, payload: PromptPayload) -> ProviderOutput:
        sections = [
            StructuredSection(
                title=title,
                content=(
                    f"目前使用 mock provider 示意 {payload.intent.label} 流程。"
                    "上下文、模板與回傳 schema 已經串通，後續可切換到真實 LLM。"
                ),
            )
            for title in payload.sections
        ]
        answer = (
            f"目前這是 {payload.intent.label} 的 mock 回覆。"
            "系統已經完成 intent router、context builder、prompt composer 與 provider 抽象層串接，"
            "可用來驗證前後端流程與資料結構。"
        )
        return ProviderOutput(
            answer=answer,
            sections=sections,
            follow_ups=payload.follow_ups,
            provider_label="Mock chat provider",
            provider_type="provider",
            provider_detail="local scaffold response",
        )
