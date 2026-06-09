from datetime import datetime, timedelta, timezone

from app.ai.types import ContextPacket, IntentResult, ProviderOutput
from app.schemas.chat import ChatCard, ChatIntent, ChatResponse
from app.schemas.common import SourceAttribution

TAIPEI_TZ = timezone(timedelta(hours=8))
DISCLAIMER_TEXT = "此內容為資訊整理與分析輔助，非買賣建議。"


def format_chat_response(intent: IntentResult, context: ContextPacket, provider_output: ProviderOutput) -> ChatResponse:
    stock_context = context.structured_data.get("stock_context") or {}
    data_timestamp = stock_context.get("data_time") or datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M")
    cards = [ChatCard(title=section.title, content=section.content) for section in provider_output.sections]
    stock_sources = [SourceAttribution(**source) for source in stock_context.get("sources", [])]
    sources = stock_sources or [
        SourceAttribution(label="Internal structured data", type="internal", detail="market / stock / watchlist context"),
    ]
    sources.append(
        SourceAttribution(
            label=provider_output.provider_label,
            type=provider_output.provider_type,
            detail=provider_output.provider_detail,
        )
    )
    return ChatResponse(
        intent=ChatIntent(key=intent.key, label=intent.label),
        answer=provider_output.answer,
        cards=cards,
        sections=provider_output.sections,
        followUpQuestions=provider_output.follow_ups,
        followUps=provider_output.follow_ups,
        sources=sources,
        dataTime=data_timestamp,
        dataTimestamp=data_timestamp,
        disclaimer=DISCLAIMER_TEXT,
        usedContext=context.used_context,
    )
