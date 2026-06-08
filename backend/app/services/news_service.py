from app.data.mock_stock_data import NEWS_ITEMS
from app.schemas.stock import NewsItem


def get_news_snapshot(
    symbols: list[str] | None = None,
    selected_news_ids: list[str] | None = None,
    limit: int = 5,
) -> list[NewsItem]:
    items = NEWS_ITEMS

    if selected_news_ids:
        selected = [item for item in items if item.id in set(selected_news_ids)]
        if selected:
            return selected[:limit]

    if symbols:
        matched = [item for item in items if set(item.symbols) & set(symbols)]
        if matched:
            return matched[:limit]

    return items[:limit]
