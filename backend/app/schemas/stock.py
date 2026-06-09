from pydantic import BaseModel, Field

from app.schemas.common import SourceAttribution


class MarketQuote(BaseModel):
    symbol: str
    name: str
    price: str
    change: str
    change_percent: str
    open: str
    high: str
    low: str
    previous_close: str
    volume: str
    trade_value: str
    market_status: str
    data_timestamp: str


class StockProfile(BaseModel):
    symbol: str
    name: str
    company_name: str
    market: str
    industry: str
    business: str
    capital: str
    listed_date: str
    established_date: str
    chairman: str
    general_manager: str
    website: str
    address: str


class FinancialMetric(BaseModel):
    key: str
    label: str
    value: str
    period: str | None = None
    unit: str | None = None


class ChipTradingMetric(BaseModel):
    key: str
    label: str
    value: str
    period: str | None = None


class NewsItem(BaseModel):
    id: str
    title: str
    summary: str
    source: str
    published_at: str
    symbols: list[str] = Field(default_factory=list)
    topic_tags: list[str] = Field(default_factory=list)
    sentiment: str = "neutral"


class WatchlistHolding(BaseModel):
    symbol: str
    name: str
    category: str
    thesis: str
    trigger: str


class Watchlist(BaseModel):
    id: str
    name: str
    description: str
    symbols: list[str] = Field(default_factory=list)
    holdings: list[WatchlistHolding] = Field(default_factory=list)


class UserPreferences(BaseModel):
    user_id: str
    focus_sectors: list[str] = Field(default_factory=list)
    risk_level: str
    preferred_holding_period: str
    favorite_symbols: list[str] = Field(default_factory=list)
    custom_watchlist_ids: list[str] = Field(default_factory=list)
    notes: str = ""


class StockSnapshot(BaseModel):
    symbol: str
    name: str
    profile: StockProfile
    quote: MarketQuote
    financial_metrics: list[FinancialMetric] = Field(default_factory=list)
    chip_trading: list[ChipTradingMetric] = Field(default_factory=list)
    news_items: list[NewsItem] = Field(default_factory=list)
    summary: str = ""


class MarketSnapshot(BaseModel):
    market: str
    updated_at: str
    headline: str
    breadth: str


class PeerStockQuote(BaseModel):
    symbol: str
    name: str
    industry: str
    price: str
    change: str
    change_percent: str


class StockSectorContext(BaseModel):
    name: str
    peers: list[PeerStockQuote] = Field(default_factory=list)


class StockContext(BaseModel):
    symbol: str
    name: str
    profile: StockProfile
    quote: MarketQuote
    financials: list[FinancialMetric] = Field(default_factory=list)
    chips: list[ChipTradingMetric] = Field(default_factory=list)
    news: list[NewsItem] = Field(default_factory=list)
    sector: StockSectorContext
    data_time: str
    sources: list[SourceAttribution] = Field(default_factory=list)
    is_in_watchlist: bool = False
    watchlist_ids: list[str] = Field(default_factory=list)
    watchlist_names: list[str] = Field(default_factory=list)
    summary: str = ""
