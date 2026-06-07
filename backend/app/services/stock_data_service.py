def get_stock_snapshot(symbol: str | None) -> dict[str, str]:
    if not symbol:
        return {}
    return {
        "symbol": symbol,
        "label": f"Stock {symbol}",
    }
