from app.data.mock_stock_data import STOCK_SNAPSHOTS
from app.schemas.stock import StockSnapshot


def get_stock_snapshot(symbol: str | None) -> StockSnapshot | None:
    if not symbol:
        return None
    return STOCK_SNAPSHOTS.get(symbol)


def list_stock_snapshots(symbols: list[str] | None = None) -> list[StockSnapshot]:
    if not symbols:
        return list(STOCK_SNAPSHOTS.values())
    return [snapshot for symbol in symbols if (snapshot := STOCK_SNAPSHOTS.get(symbol))]
