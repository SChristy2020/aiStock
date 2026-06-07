def get_watchlist_snapshot(watchlist_ids: list[str] | None = None) -> dict[str, object]:
    return {
        "watchlistIds": watchlist_ids or [],
    }
