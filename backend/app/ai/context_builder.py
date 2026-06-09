import re

from app.ai.types import ContextPacket, IntentResult
from app.repositories.user_preferences_repository import UserPreferencesRepository
from app.schemas.chat import ChatRequest
from app.schemas.common import UsedContext
from app.services.market_data_service import get_market_snapshot
from app.services.news_service import get_news_snapshot
from app.services.stock_context_service import get_stock_context
from app.services.watchlist_service import get_watchlist_snapshot

preferences_repository = UserPreferencesRepository()


def build_context(request: ChatRequest, intent: IntentResult) -> ContextPacket:
    page_context = request.pageContext
    user_context = request.userContext
    used_context = UsedContext(
        page_type=page_context.pageType if page_context else None,
        entity_type=page_context.entityType if page_context else None,
        entity_id=page_context.entityId if page_context else None,
        source_view=page_context.sourceView if page_context else None,
        selected_symbols=user_context.selectedSymbols if user_context else [],
        selected_filters=user_context.selectedFilters if user_context else [],
        selected_news_ids=user_context.selectedNewsIds if user_context else [],
    )

    market_snapshot = get_market_snapshot()
    user_id = request.userId or request.sessionId or "guest"
    user_preferences = preferences_repository.get_preferences(user_id)

    stock_symbol = infer_stock_symbol(request, used_context)
    selected_symbols = user_context.selectedSymbols if user_context else []
    related_symbols = [symbol for symbol in [stock_symbol, *selected_symbols] if symbol]
    unique_symbols = list(dict.fromkeys(related_symbols))
    watchlist_ids = user_context.watchlistIds if user_context and user_context.watchlistIds else user_preferences.custom_watchlist_ids

    stock_context = get_stock_context(
        stock_symbol,
        user_id=user_id,
        watchlist_ids=watchlist_ids,
        selected_news_ids=user_context.selectedNewsIds if user_context else [],
    )
    news_items = get_news_snapshot(
        symbols=unique_symbols,
        selected_news_ids=user_context.selectedNewsIds if user_context else [],
    )
    watchlists = get_watchlist_snapshot(watchlist_ids)

    structured_data = {
        "intent": {"key": intent.key, "label": intent.label},
        "market_snapshot": market_snapshot,
        "selected_symbols": unique_symbols,
        "stock_context": stock_context.model_dump() if stock_context else None,
        "news_items": [item.model_dump() for item in news_items],
        "watchlists": [watchlist.model_dump() for watchlist in watchlists],
        "user_preferences": user_preferences.model_dump(),
    }

    facts = [
        f"Intent: {intent.label}",
        f"Question: {request.question}",
    ]

    if used_context.page_type:
        facts.append(f"Page: {used_context.page_type}")
    if used_context.entity_id:
        facts.append(f"Entity: {used_context.entity_id}")
    if unique_symbols:
        facts.append(f"Symbols: {', '.join(unique_symbols)}")

    facts.append(f"Market data time: {market_snapshot['updatedAt']}")
    facts.append(f"Market headline: {market_snapshot['headline']}")

    if stock_context:
        facts.append(
            f"Stock summary: {stock_context.name} / {stock_context.quote.price} / {stock_context.profile.industry}"
        )
        facts.append(
            f"Watchlist membership: {'yes' if stock_context.is_in_watchlist else 'no'}"
        )
    if news_items:
        facts.append(f"News count: {len(news_items)}")
    if watchlists:
        total_symbols = sum(len(item.symbols) for item in watchlists)
        facts.append(f"Watchlists: {len(watchlists)} groups / {total_symbols} symbols")

    facts.append(
        f"User preference: {user_preferences.risk_level} / {user_preferences.preferred_holding_period}"
    )

    return ContextPacket(
        question=request.question,
        used_context=used_context,
        facts=facts,
        structured_data=structured_data,
    )


def infer_stock_symbol(request: ChatRequest, used_context: UsedContext) -> str | None:
    if request.entityContext and request.entityContext.symbol:
        return request.entityContext.symbol
    if used_context.entity_type == "stock" and used_context.entity_id:
        return used_context.entity_id

    match = re.search(r"(?:^|[^\d])(\d{4})(?:[^\d]|$)", request.question or "")
    return match.group(1) if match else used_context.entity_id
