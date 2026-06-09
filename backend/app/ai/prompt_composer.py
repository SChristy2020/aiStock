import json

from app.ai.templates.market_summary import build_market_follow_ups, build_market_sections
from app.ai.templates.news_impact import build_news_follow_ups, build_news_sections
from app.ai.templates.risk_check import build_risk_follow_ups, build_risk_sections
from app.ai.templates.sector_analysis import build_sector_follow_ups, build_sector_sections
from app.ai.templates.stock_analysis import (
    build_stock_follow_ups,
    build_stock_guardrails,
    build_stock_sections,
)
from app.ai.templates.watchlist_review import build_watchlist_follow_ups, build_watchlist_sections
from app.ai.types import ContextPacket, IntentResult, PromptPayload


def compose_prompt(intent: IntentResult, context: ContextPacket) -> PromptPayload:
    sections, follow_ups = _sections_for_intent(intent.key)
    structured_block = json.dumps(context.structured_data, ensure_ascii=False, indent=2)
    guardrails = _guardrails_for_intent(intent.key)
    prompt_text = "\n".join(
        [
            f"[{intent.label}] {context.question}",
            *context.facts,
            "[instructions]",
            *guardrails,
            "[structured_data]",
            structured_block,
        ]
    )
    return PromptPayload(
        intent=intent,
        context=context,
        sections=sections,
        prompt_text=prompt_text,
        follow_ups=follow_ups,
    )


def _sections_for_intent(intent_key: str) -> tuple[list[str], list[str]]:
    if intent_key == "stock":
        return build_stock_sections(), build_stock_follow_ups()
    if intent_key == "sector":
        return build_sector_sections(), build_sector_follow_ups()
    if intent_key == "watchlist":
        return build_watchlist_sections(), build_watchlist_follow_ups()
    if intent_key == "news":
        return build_news_sections(), build_news_follow_ups()
    if intent_key == "risk":
        return build_risk_sections(), build_risk_follow_ups()
    return build_market_sections(), build_market_follow_ups()


def _guardrails_for_intent(intent_key: str) -> list[str]:
    base_guardrails = [
        "回答要引用可見的 context 與 structured_data，不要脫離上下文自由發揮。",
        "若沒有足夠資料，直接說明資料不足，不要假裝完整。",
        "answer.lead 的第一句必須先正面回應使用者問題，再補充原因與資料依據。",
        "若使用者問是否適合入場、追價、買進或賣出，第一句要先用婉轉判斷回答，例如「偏適合觀察入場」、「適合小部位分批」、「目前追價風險偏高，較適合等待拉回」、「資料不足，暫不適合直接判斷」。",
        "避免絕對語氣與投資指令，不使用「一定要入場」、「必買」、「必賣」、「保證」、「穩賺」等字眼。",
        "數據、基本面、技術面、籌碼與風險說明放在第一句之後。",
    ]
    if intent_key == "stock":
        return [*base_guardrails, *build_stock_guardrails()]
    return base_guardrails
