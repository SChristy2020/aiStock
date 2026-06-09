import json

from app.ai.templates.market_summary import build_market_follow_ups, build_market_sections
from app.ai.templates.news_impact import build_news_follow_ups, build_news_sections
from app.ai.templates.risk_check import build_risk_follow_ups, build_risk_sections
from app.ai.templates.sector_analysis import build_sector_follow_ups, build_sector_sections
from app.ai.templates.stock_analysis import build_stock_follow_ups, build_stock_sections
from app.ai.templates.watchlist_review import build_watchlist_follow_ups, build_watchlist_sections
from app.ai.types import ContextPacket, IntentResult, PromptPayload


def compose_prompt(intent: IntentResult, context: ContextPacket) -> PromptPayload:
    sections, follow_ups = _sections_for_intent(intent.key)
    structured_block = json.dumps(context.structured_data, ensure_ascii=False, indent=2)
    prompt_text = "\n".join(
        [
            f"[{intent.label}] {context.question}",
            *context.facts,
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
