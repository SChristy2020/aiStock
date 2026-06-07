from app.ai.types import ContextPacket, IntentResult
from app.schemas.chat import ChatRequest
from app.schemas.common import UsedContext
from app.services.market_data_service import get_market_snapshot
from app.services.news_service import get_news_snapshot
from app.services.stock_data_service import get_stock_snapshot
from app.services.watchlist_service import get_watchlist_snapshot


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

    facts = [f"問題類型：{intent.label}", f"使用者問題：{request.question}"]

    if used_context.page_type:
        facts.append(f"頁面來源：{used_context.page_type}")
    if used_context.entity_id:
        facts.append(f"目前上下文：{used_context.entity_id}")
    if used_context.selected_symbols:
        facts.append(f"已選股票：{', '.join(used_context.selected_symbols)}")

    facts.append(f"市場資料：{get_market_snapshot()['updatedAt']}")

    if intent.key == "stock":
        stock_symbol = request.entityContext.symbol if request.entityContext and request.entityContext.symbol else used_context.entity_id
        stock_snapshot = get_stock_snapshot(stock_symbol)
        if stock_snapshot:
            facts.append(f"個股快照：{stock_snapshot['label']}")
    elif intent.key == "news":
        facts.append(f"新聞資料：{get_news_snapshot()['label']}")
    elif intent.key == "watchlist":
        watchlist_snapshot = get_watchlist_snapshot(user_context.watchlistIds if user_context else [])
        facts.append(f"自選股清單：{len(watchlist_snapshot['watchlistIds'])} 組追蹤")

    return ContextPacket(question=request.question, used_context=used_context, facts=facts)
