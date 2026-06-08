from app.ai.types import ContextPacket, IntentResult
from app.repositories.user_preferences_repository import UserPreferencesRepository
from app.schemas.chat import ChatRequest
from app.schemas.common import UsedContext
from app.services.market_data_service import get_market_snapshot
from app.services.news_service import get_news_snapshot
from app.services.stock_data_service import get_stock_snapshot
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

    stock_symbol = request.entityContext.symbol if request.entityContext and request.entityContext.symbol else used_context.entity_id
    selected_symbols = user_context.selectedSymbols if user_context else []
    related_symbols = [symbol for symbol in [stock_symbol, *selected_symbols] if symbol]
    unique_symbols = list(dict.fromkeys(related_symbols))

    stock_snapshot = get_stock_snapshot(stock_symbol)
    news_items = get_news_snapshot(
        symbols=unique_symbols,
        selected_news_ids=user_context.selectedNewsIds if user_context else [],
    )
    watchlist_ids = user_context.watchlistIds if user_context and user_context.watchlistIds else user_preferences.custom_watchlist_ids
    watchlists = get_watchlist_snapshot(watchlist_ids)

    structured_data = {
        "intent": {"key": intent.key, "label": intent.label},
        "market_snapshot": market_snapshot,
        "selected_symbols": unique_symbols,
        "stock_snapshot": stock_snapshot.model_dump() if stock_snapshot else None,
        "news_items": [item.model_dump() for item in news_items],
        "watchlists": [watchlist.model_dump() for watchlist in watchlists],
        "user_preferences": user_preferences.model_dump(),
    }

    facts = [f"問題類型：{intent.label}", f"使用者問題：{request.question}"]

    if used_context.page_type:
        facts.append(f"頁面來源：{used_context.page_type}")
    if used_context.entity_id:
        facts.append(f"目前上下文：{used_context.entity_id}")
    if unique_symbols:
        facts.append(f"已選股票：{', '.join(unique_symbols)}")

    facts.append(f"市場資料時間：{market_snapshot['updatedAt']}")
    facts.append(f"市場摘要：{market_snapshot['headline']}")

    if stock_snapshot:
        facts.append(f"個股摘要：{stock_snapshot.name} / {stock_snapshot.quote.price} / {stock_snapshot.profile.industry}")
    if news_items:
        facts.append(f"新聞筆數：{len(news_items)}")
    if watchlists:
        facts.append(f"自選股清單：{len(watchlists)} 組，共 {sum(len(item.symbols) for item in watchlists)} 檔")

    facts.append(f"使用者偏好：{user_preferences.risk_level} / {user_preferences.preferred_holding_period}")

    return ContextPacket(
        question=request.question,
        used_context=used_context,
        facts=facts,
        structured_data=structured_data,
    )
