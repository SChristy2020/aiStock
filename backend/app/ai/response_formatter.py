from datetime import datetime, timedelta, timezone

from app.ai.types import ContextPacket, ProviderOutput
from app.schemas.chat import ChatResponse
from app.schemas.common import SourceAttribution

TAIPEI_TZ = timezone(timedelta(hours=8))


def format_chat_response(context: ContextPacket, provider_output: ProviderOutput) -> ChatResponse:
    return ChatResponse(
        answer=provider_output.answer,
        sections=provider_output.sections,
        followUps=provider_output.follow_ups,
        sources=[
            SourceAttribution(label="Internal structured data", type="internal", detail="market / stock / watchlist context"),
            SourceAttribution(label="Mock chat provider", type="provider", detail="pipeline scaffold"),
        ],
        dataTimestamp=datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M"),
        usedContext=context.used_context,
    )
