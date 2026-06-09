import json
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from fastapi import HTTPException

from app.repositories.user_preferences_repository import UserPreferencesRepository
from app.schemas.common import SourceAttribution
from app.schemas.stock import PeerStockQuote, StockContext, StockSectorContext
from app.services.news_service import get_news_snapshot
from app.services.official_stock_context_service import get_official_stock_context
from app.services.stock_data_service import get_stock_snapshot, list_stock_snapshots
from app.services.watchlist_service import get_watchlist_snapshot

preferences_repository = UserPreferencesRepository()
YAHOO_CHART_URL_TEMPLATE = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.TW?range=6mo&interval=1d"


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
        official_context = _overlay_live_quote(official_context)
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


def _overlay_live_quote(context: StockContext) -> StockContext:
    live_quote = _fetch_yahoo_live_quote(context.symbol)
    if not live_quote:
        return context

    quote = context.quote
    current_price = live_quote.get("price") or _parse_number(quote.price)
    previous_close = live_quote.get("previous_close") or _parse_number(quote.previous_close)
    change = live_quote.get("change")
    if change is None and current_price is not None and previous_close is not None:
        change = current_price - previous_close

    change_percent = live_quote.get("change_percent")
    if change_percent is None and change is not None and previous_close:
        change_percent = change / previous_close * 100

    updated_quote = quote.model_copy(
        update={
            "price": _format_decimal(current_price, quote.price),
            "change": _format_signed_decimal(change, quote.change),
            "change_percent": _format_percent(change_percent, quote.change_percent),
            "open": _format_decimal(live_quote.get("open"), quote.open),
            "high": _format_decimal(live_quote.get("high"), quote.high),
            "low": _format_decimal(live_quote.get("low"), quote.low),
            "previous_close": _format_decimal(previous_close, quote.previous_close),
        }
    )

    updated_sources = list(context.sources)
    if not any(source.label == "Yahoo Finance chart" for source in updated_sources):
        updated_sources.append(SourceAttribution(label="Yahoo Finance chart", type="official", detail=f"symbol:{context.symbol}.TW"))

    updated_summary = context.summary
    if context.name:
        industry = context.profile.industry or "-"
        updated_summary = f"{context.name} 目前採用 TWSE 與 Yahoo Finance 資料整合，所屬產業為 {industry}，當日漲跌幅為 {updated_quote.change_percent}。"

    return context.model_copy(
        update={
            "quote": updated_quote,
            "data_time": updated_quote.data_timestamp,
            "sources": updated_sources,
            "summary": updated_summary,
        }
    )


def _fetch_yahoo_live_quote(symbol: str) -> dict[str, float | None]:
    request = Request(
        YAHOO_CHART_URL_TEMPLATE.format(symbol=quote(symbol)),
        headers={
            "Accept": "application/json",
            "User-Agent": "aiStock/0.2 (+https://localhost)",
        },
    )
    try:
        with urlopen(request, timeout=12) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, json.JSONDecodeError, TimeoutError):
        return {}

    result = (payload.get("chart", {}).get("result") or [{}])[0]
    meta = result.get("meta", {})
    quote_rows = (result.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote_rows.get("close") or []

    price = _parse_number(meta.get("regularMarketPrice")) or _last_valid_number(closes)
    previous_close = _previous_valid_number(closes)
    if previous_close is None:
        previous_close = _parse_number(meta.get("chartPreviousClose")) or _parse_number(meta.get("previousClose"))
    change = _parse_number(meta.get("regularMarketChange"))
    if change is None and price is not None and previous_close is not None:
        change = price - previous_close

    change_percent = _parse_number(str(meta.get("regularMarketChangePercent", "")).replace("%", ""))
    if change_percent is None and change is not None and previous_close:
        change_percent = change / previous_close * 100

    return {
        "price": price,
        "change": change,
        "change_percent": change_percent,
        "previous_close": previous_close,
        "open": _last_valid_number(quote_rows.get("open") or []),
        "high": _last_valid_number(quote_rows.get("high") or []),
        "low": _last_valid_number(quote_rows.get("low") or []),
    }


def _last_valid_number(values: list[object]) -> float | None:
    for value in reversed(values):
        number = _parse_number(value)
        if number is not None:
            return number
    return None


def _previous_valid_number(values: list[object]) -> float | None:
    found_current = False
    for value in reversed(values):
        number = _parse_number(value)
        if number is None:
            continue
        if not found_current:
            found_current = True
            continue
        return number
    return None


def _parse_number(value: object) -> float | None:
    text = str(value or "").strip().replace(",", "")
    if not text or text in {"-", "--", "N/A"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _format_decimal(value: float | None, fallback: str) -> str:
    return f"{value:.2f}" if value is not None else fallback


def _format_signed_decimal(value: float | None, fallback: str) -> str:
    return f"{value:+.2f}" if value is not None else fallback


def _format_percent(value: float | None, fallback: str) -> str:
    return f"{value:+.2f}%" if value is not None else fallback
