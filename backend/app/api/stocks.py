from typing import Annotated

from fastapi import APIRouter, Query

from app.schemas.stock import StockContext
from app.services.stock_context_service import require_stock_context

router = APIRouter(tags=["stocks"])


def fetch_stock_context(
    symbol: str,
    userId: str | None = None,
    watchlistIds: list[str] | None = None,
    selectedNewsIds: list[str] | None = None,
) -> StockContext:
    return require_stock_context(
        symbol,
        user_id=userId,
        watchlist_ids=watchlistIds,
        selected_news_ids=selectedNewsIds,
    )


@router.get("/api/stocks/{symbol}/context", response_model=StockContext)
def get_stock_context(
    symbol: str,
    userId: str | None = None,
    watchlistIds: Annotated[list[str] | None, Query()] = None,
    selectedNewsIds: Annotated[list[str] | None, Query()] = None,
) -> StockContext:
    return fetch_stock_context(
        symbol,
        userId=userId,
        watchlistIds=watchlistIds,
        selectedNewsIds=selectedNewsIds,
    )
