from app.data.mock_stock_data import WATCHLISTS
from app.schemas.stock import Watchlist


def get_watchlist_snapshot(watchlist_ids: list[str] | None = None) -> list[Watchlist]:
    ids = watchlist_ids or ["default-watchlist"]
    return [watchlist for watchlist_id in ids if (watchlist := WATCHLISTS.get(watchlist_id))]
