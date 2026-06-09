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
        return ProviderOutput(
            answer={
                "lead": f"目前較適合先把這題當作 {payload.intent.label} 情境觀察，後續再依正式資料判斷是否提高部位。",
                "highlights": [
                    {"label": "資料來源", "value": "mock provider", "tone": "neutral"},
                    {"label": "流程狀態", "value": "schema 已串接", "tone": "positive"},
                ],
                "summaryLines": [
                    "系統已經完成 intent router、context builder、prompt composer 與 provider 抽象層串接。",
                    "目前可用來驗證前後端流程與資料結構。",
                ],
            },
            sections=sections,
            follow_ups=payload.follow_ups,
            provider_label="Mock chat provider",
            provider_type="provider",
            provider_detail="local scaffold response",
        )
