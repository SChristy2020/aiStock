from app.data.mock_stock_data import MARKET_SNAPSHOT


def get_market_snapshot() -> dict[str, str]:
    return {
        "market": MARKET_SNAPSHOT.market,
        "updatedAt": MARKET_SNAPSHOT.updated_at,
        "headline": MARKET_SNAPSHOT.headline,
        "breadth": MARKET_SNAPSHOT.breadth,
    }
