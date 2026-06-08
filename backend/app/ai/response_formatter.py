from datetime import datetime, timedelta, timezone

from app.ai.types import ContextPacket, IntentResult, ProviderOutput
from app.schemas.chat import ChatCard, ChatIntent, ChatResponse
from app.schemas.common import SourceAttribution

TAIPEI_TZ = timezone(timedelta(hours=8))
DISCLAIMER_TEXT = "此內容為資訊整理與分析輔助，非買賣建議。"


def format_chat_response(intent: IntentResult, context: ContextPacket, provider_output: ProviderOutput) -> ChatResponse:
    data_timestamp = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M")
    cards = [ChatCard(title=section.title, content=section.content) for section in provider_output.sections]
    return ChatResponse(
        intent=ChatIntent(key=intent.key, label=intent.label),
        answer=provider_output.answer,
        cards=cards,
        sections=provider_output.sections,
        followUpQuestions=provider_output.follow_ups,
        followUps=provider_output.follow_ups,
        sources=[
            SourceAttribution(label="Internal structured data", type="internal", detail="market / stock / watchlist context"),
            SourceAttribution(label="Mock chat provider", type="provider", detail="pipeline scaffold"),
        ],
        dataTime=data_timestamp,
        dataTimestamp=data_timestamp,
        disclaimer=DISCLAIMER_TEXT,
        usedContext=context.used_context,
    )
