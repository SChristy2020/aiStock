from app.ai.providers.base import BaseChatProvider
from app.ai.types import PromptPayload, ProviderOutput
from app.schemas.common import StructuredSection


class FallbackChatProvider(BaseChatProvider):
    def generate(self, payload: PromptPayload) -> ProviderOutput:
        sections = [
            StructuredSection(
                title=title,
                content="AI 服務暫時無法完成這一段分析，建議先參考頁面上的現有資料與風險提醒。",
            )
            for title in payload.sections
        ]
        answer = (
            "AI 服務目前暫時不可用，因此這次先不提供自動生成分析。"
            "你仍可先參考目前頁面的股價、財務、籌碼、新聞與資料時間，再稍後重試。"
        )
        return ProviderOutput(
            answer=answer,
            sections=sections,
            follow_ups=[
                "稍後再試一次 AI 分析",
                "先幫我整理目前頁面上的重點資料",
                "告訴我這檔接下來該觀察哪些欄位",
            ],
            provider_label="Fallback chat provider",
            provider_type="fallback",
            provider_detail="provider unavailable or request failed",
        )
