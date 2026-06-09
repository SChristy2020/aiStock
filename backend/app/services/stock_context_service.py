from fastapi import HTTPException

from app.repositories.user_preferences_repository import UserPreferencesRepository
from app.schemas.common import SourceAttribution
from app.schemas.stock import PeerStockQuote, StockContext, StockSectorContext
from app.services.news_service import get_news_snapshot
from app.services.official_stock_context_service import get_official_stock_context
from app.services.stock_data_service import get_stock_snapshot, list_stock_snapshots
from app.services.watchlist_service import get_watchlist_snapshot

preferences_repository = UserPreferencesRepository()


def get_stock_context(
    symbol: str | None,
    *,
    user_id: str | None = None,
    watchlist_ids: list[str] | None = None,
    selected_news_ids: list[str] | None = None,
) -> StockContext | None:
    user_preferences = preferences_repository.get_preferences(user_id or "guest")
    effective_watchlist_ids = watchlist_ids or user_preferences.custom_watchlist_ids
    watchlists = get_watchlist_snapshot(effective_watchlist_ids)
    official_context = get_official_stock_context(symbol)
    if official_context is not None:
        news_items = get_news_snapshot(symbols=[official_context.symbol], selected_news_ids=selected_news_ids)
        matched_watchlists = [watchlist for watchlist in watchlists if official_context.symbol in watchlist.symbols]
        return official_context.model_copy(
            update={
                "news": news_items,
                "sources": [
                    *official_context.sources,
                    SourceAttribution(label="Mock news snapshot", type="mock", detail=f"news:{len(news_items)}"),
                    SourceAttribution(label="Mock watchlist snapshot", type="mock", detail=f"watchlists:{len(watchlists)}"),
                ],
                "is_in_watchlist": bool(matched_watchlists),
                "watchlist_ids": [watchlist.id for watchlist in matched_watchlists],
                "watchlist_names": [watchlist.name for watchlist in matched_watchlists],
            }
        )

    stock_snapshot = get_stock_snapshot(symbol)
    if stock_snapshot is None:
        return None

    news_items = get_news_snapshot(symbols=[stock_snapshot.symbol], selected_news_ids=selected_news_ids)

    matched_watchlists = [watchlist for watchlist in watchlists if stock_snapshot.symbol in watchlist.symbols]
    peer_quotes = _build_peer_quotes(stock_snapshot.symbol, stock_snapshot.profile.industry)

    return StockContext(
        symbol=stock_snapshot.symbol,
        name=stock_snapshot.name,
        profile=stock_snapshot.profile,
        quote=stock_snapshot.quote,
        financials=stock_snapshot.financial_metrics,
        chips=stock_snapshot.chip_trading,
        news=news_items,
        sector=StockSectorContext(
            name=stock_snapshot.profile.industry,
            peers=peer_quotes,
        ),
        data_time=stock_snapshot.quote.data_timestamp,
        sources=[
            SourceAttribution(label="Mock stock snapshot", type="mock", detail=f"symbol:{stock_snapshot.symbol}"),
            SourceAttribution(label="Mock news snapshot", type="mock", detail=f"news:{len(news_items)}"),
            SourceAttribution(label="Mock watchlist snapshot", type="mock", detail=f"watchlists:{len(watchlists)}"),
        ],
        is_in_watchlist=bool(matched_watchlists),
        watchlist_ids=[watchlist.id for watchlist in matched_watchlists],
        watchlist_names=[watchlist.name for watchlist in matched_watchlists],
        summary=stock_snapshot.summary,
    )


def require_stock_context(
    symbol: str | None,
    *,
    user_id: str | None = None,
    watchlist_ids: list[str] | None = None,
    selected_news_ids: list[str] | None = None,
) -> StockContext:
    stock_context = get_stock_context(
        symbol,
        user_id=user_id,
        watchlist_ids=watchlist_ids,
        selected_news_ids=selected_news_ids,
    )
    if stock_context is None:
        raise HTTPException(status_code=404, detail="stock context not found")
    return stock_context


def _build_peer_quotes(symbol: str, industry: str) -> list[PeerStockQuote]:
    peers = []
    for snapshot in list_stock_snapshots():
        if snapshot.symbol == symbol:
            continue
        if snapshot.profile.industry != industry:
            continue
        peers.append(
            PeerStockQuote(
                symbol=snapshot.symbol,
                name=snapshot.name,
                industry=snapshot.profile.industry,
                price=snapshot.quote.price,
                change=snapshot.quote.change,
                change_percent=snapshot.quote.change_percent,
            )
        )
    return peers[:4]
