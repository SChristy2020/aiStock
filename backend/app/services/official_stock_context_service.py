import json
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import quote
from urllib.error import URLError
from urllib.request import Request, urlopen

from app.schemas.common import SourceAttribution
from app.schemas.stock import ChipTradingMetric, FinancialMetric, MarketQuote, PeerStockQuote, StockContext, StockProfile, StockSectorContext

TWSE_BASE_URL = "https://openapi.twse.com.tw/v1"
TPEX_BASE_URL = "https://www.tpex.org.tw/openapi/v1"
TAIPEI_TZ = timezone(timedelta(hours=8))
CACHE_TTL_SECONDS = 300
YAHOO_CHART_URL_TEMPLATE = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.TW?range=6mo&interval=1d"

_official_context_cache: dict[str, dict[str, Any]] = {}
_official_dataset_cache: dict[str, dict[str, Any]] = {}

INDUSTRY_NAMES = {
    "01": "水泥工業",
    "02": "食品工業",
    "03": "塑膠工業",
    "04": "紡織纖維",
    "05": "電機機械",
    "06": "電器電纜",
    "08": "玻璃陶瓷",
    "09": "造紙工業",
    "10": "鋼鐵工業",
    "11": "橡膠工業",
    "12": "汽車工業",
    "14": "建材營造",
    "15": "航運業",
    "16": "觀光事業",
    "17": "金融保險",
    "18": "貿易百貨",
    "20": "其他",
    "21": "化學工業",
    "22": "生技醫療",
    "23": "油電燃氣",
    "24": "半導體業",
    "25": "電腦及週邊設備",
    "26": "光電業",
    "27": "通信網路業",
    "28": "電子零組件業",
    "29": "電子通路業",
    "30": "資訊服務業",
    "31": "其他電子業",
    "32": "文化創意業",
    "33": "農業科技業",
    "34": "電子商務",
    "35": "綠能環保",
    "36": "數位雲端",
    "37": "運動休閒",
    "38": "居家生活",
    "80": "管理股票",
}


def get_official_stock_context(symbol: str | None) -> StockContext | None:
    normalized_symbol = clean_text(symbol)
    if not normalized_symbol.isdigit() or len(normalized_symbol) != 4:
        return None

    cached = _official_context_cache.get(normalized_symbol)
    if cached and cached["expires_at"] > time.time():
        return cached["payload"]

    context = _build_twse_context(normalized_symbol) or _build_tpex_context(normalized_symbol)
    if context is None:
        return None

    _official_context_cache[normalized_symbol] = {
        "expires_at": time.time() + CACHE_TTL_SECONDS,
        "payload": context,
    }
    return context


def _build_twse_context(symbol: str) -> StockContext | None:
    stock_rows = _cached_dataset("twse_stock_day_all", lambda: _fetch_openapi_rows(TWSE_BASE_URL, "/exchangeReport/STOCK_DAY_ALL"))
    row = next((item for item in stock_rows if clean_text(item.get("Code")) == symbol), None)
    if row is None:
        return None

    profiles = _cached_dataset("twse_profiles", lambda: _fetch_openapi_rows(TWSE_BASE_URL, "/opendata/t187ap03_L"))
    profile_row = next((item for item in profiles if clean_text(item.get("公司代號")) == symbol), {})
    valuation_rows = _cached_dataset("twse_bwibbu", lambda: _fetch_openapi_rows(TWSE_BASE_URL, "/exchangeReport/BWIBBU_ALL"))
    valuation_row = next((item for item in valuation_rows if clean_text(item.get("Code")) == symbol), {})

    name = clean_text(row.get("Name")) or clean_text(profile_row.get("公司簡稱")) or symbol
    industry = industry_display(profile_row.get("產業別")) or "上市股票"
    quote = MarketQuote(
        symbol=symbol,
        name=name,
        price=format_decimal(parse_number(row.get("ClosingPrice")), 2),
        change=format_signed_decimal(parse_number(row.get("Change")), 2),
        change_percent=format_percent_from_close(row.get("ClosingPrice"), row.get("Change")),
        open="-",
        high="-",
        low="-",
        previous_close=format_decimal(previous_close_from_change(row.get("ClosingPrice"), row.get("Change")), 2),
        volume=format_integer(parse_number(row.get("TradeVolume"))),
        trade_value=format_integer(parse_number(row.get("TradeValue"))),
        market_status="延遲行情",
        data_timestamp=current_timestamp(),
    )

    peer_quotes = _build_twse_peers(symbol, industry, stock_rows, profiles)
    return StockContext(
        symbol=symbol,
        name=name,
        profile=StockProfile(
            symbol=symbol,
            name=name,
            company_name=clean_text(profile_row.get("公司名稱")) or name,
            market="TWSE",
            industry=industry,
            business=first_text(profile_row, ["主要經營業務", "主要產品", "產品/業務", "營業項目"]) or "-",
            capital=format_capital(profile_row.get("實收資本額(元)")),
            listed_date=first_text(profile_row, ["上市日期"]) or "-",
            established_date=first_text(profile_row, ["成立日期"]) or "-",
            chairman=first_text(profile_row, ["董事長", "董事長姓名"]) or "-",
            general_manager=first_text(profile_row, ["總經理", "總經理姓名"]) or "-",
            website=first_text(profile_row, ["網址", "公司網址"]) or "-",
            address=first_text(profile_row, ["住址", "地址"]) or "-",
        ),
        quote=quote,
        financials=_build_twse_financials(valuation_row, profile_row),
        chips=_build_quote_activity_metrics(row),
        news=[],
        sector=StockSectorContext(name=industry, peers=peer_quotes),
        data_time=quote.data_timestamp,
        sources=[
            SourceAttribution(label="TWSE STOCK_DAY_ALL", type="official", detail=f"symbol:{symbol}"),
            SourceAttribution(label="TWSE BWIBBU_ALL", type="official", detail=f"symbol:{symbol}"),
            SourceAttribution(label="TWSE t187ap03_L", type="official", detail=f"symbol:{symbol}"),
        ],
        summary=build_summary(name, quote.change_percent, industry, "上市"),
    )


def _build_tpex_context(symbol: str) -> StockContext | None:
    quote_rows = _cached_dataset("tpex_quotes", lambda: _fetch_openapi_rows(TPEX_BASE_URL, "/tpex_mainboard_quotes"))
    row = next((item for item in quote_rows if clean_text(item.get("SecuritiesCompanyCode")) == symbol), None)
    if row is None:
        return None

    valuation_rows = _cached_dataset("tpex_peratio", lambda: _fetch_openapi_rows(TPEX_BASE_URL, "/tpex_mainboard_peratio_analysis"))
    valuation_row = next((item for item in valuation_rows if clean_text(item.get("SecuritiesCompanyCode")) == symbol), {})

    name = clean_text(row.get("CompanyName")) or symbol
    quote = MarketQuote(
        symbol=symbol,
        name=name,
        price=format_decimal(parse_number(row.get("Close")), 2),
        change=format_signed_decimal(parse_number(row.get("Change")), 2),
        change_percent=format_percent_from_close(row.get("Close"), row.get("Change")),
        open=format_decimal(parse_number(row.get("Open")), 2),
        high=format_decimal(parse_number(row.get("High")), 2),
        low=format_decimal(parse_number(row.get("Low")), 2),
        previous_close=format_decimal(previous_close_from_change(row.get("Close"), row.get("Change")), 2),
        volume=format_integer(parse_number(row.get("TradingShares"))),
        trade_value=format_integer(parse_number(row.get("TransactionAmount"))),
        market_status="延遲行情",
        data_timestamp=current_timestamp(),
    )

    return StockContext(
        symbol=symbol,
        name=name,
        profile=StockProfile(
            symbol=symbol,
            name=name,
            company_name=name,
            market="TPEx",
            industry="上櫃股票",
            business="-",
            capital=format_capital(row.get("Capitals")),
            listed_date="-",
            established_date="-",
            chairman="-",
            general_manager="-",
            website="-",
            address="-",
        ),
        quote=quote,
        financials=_build_tpex_financials(valuation_row),
        chips=_build_quote_activity_metrics(row),
        news=[],
        sector=StockSectorContext(name="上櫃股票", peers=[]),
        data_time=quote.data_timestamp,
        sources=[
            SourceAttribution(label="TPEx tpex_mainboard_quotes", type="official", detail=f"symbol:{symbol}"),
            SourceAttribution(label="TPEx tpex_mainboard_peratio_analysis", type="official", detail=f"symbol:{symbol}"),
        ],
        summary=build_summary(name, quote.change_percent, "上櫃股票", "上櫃"),
    )


def _build_twse_financials(valuation_row: dict[str, Any], profile_row: dict[str, Any]) -> list[FinancialMetric]:
    metrics = []
    candidates = [
        ("pe_ratio", "本益比", valuation_row.get("PEratio")),
        ("dividend_yield", "殖利率", suffix_percent(valuation_row.get("DividendYield"))),
        ("price_book", "股價淨值比", valuation_row.get("PBratio")),
        ("capital", "實收資本額", format_capital(profile_row.get("實收資本額(元)"))),
    ]
    for key, label, value in candidates:
        text = clean_text(value)
        if text and text != "-":
            metrics.append(FinancialMetric(key=key, label=label, value=text, period="官方資料"))
    return metrics


def _build_tpex_financials(valuation_row: dict[str, Any]) -> list[FinancialMetric]:
    metrics = []
    candidates = [
        ("pe_ratio", "本益比", valuation_row.get("PriceEarningRatio")),
        ("dividend_per_share", "每股股利", format_decimal(parse_number(valuation_row.get("DividendPerShare")), 2)),
        ("dividend_yield", "殖利率", suffix_percent(valuation_row.get("YieldRatio"))),
        ("price_book", "股價淨值比", valuation_row.get("PriceBookRatio")),
    ]
    for key, label, value in candidates:
        text = clean_text(value)
        if text and text != "-":
            metrics.append(FinancialMetric(key=key, label=label, value=text, period="官方資料"))
    return metrics


def _build_quote_activity_metrics(row: dict[str, Any]) -> list[ChipTradingMetric]:
    volume = parse_number(row.get("TradeVolume") or row.get("TradingShares"))
    trade_value = parse_number(row.get("TradeValue") or row.get("TransactionAmount"))
    transactions = parse_number(row.get("Transaction") or row.get("TransactionNumber"))
    metrics = []
    if volume is not None:
        metrics.append(ChipTradingMetric(key="volume", label="成交量", value=format_integer(volume), period="當日"))
    if trade_value is not None:
        metrics.append(ChipTradingMetric(key="trade_value", label="成交值", value=format_integer(trade_value), period="當日"))
    if transactions is not None:
        metrics.append(ChipTradingMetric(key="transactions", label="成交筆數", value=format_integer(transactions), period="當日"))
    return metrics


def _build_twse_peers(
    symbol: str,
    industry: str,
    stock_rows: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
) -> list[PeerStockQuote]:
    profile_by_symbol = {clean_text(item.get("公司代號")): item for item in profiles}
    matched = []
    for row in stock_rows:
        peer_symbol = clean_text(row.get("Code"))
        if peer_symbol == symbol:
            continue
        peer_profile = profile_by_symbol.get(peer_symbol, {})
        if industry_display(peer_profile.get("產業別")) != industry:
            continue
        matched.append(
            {
                "symbol": peer_symbol,
                "name": clean_text(row.get("Name")) or peer_symbol,
                "industry": industry,
                "price": parse_number(row.get("ClosingPrice")) or 0,
                "change": parse_number(row.get("Change")) or 0,
                "trade_value": parse_number(row.get("TradeValue")) or 0,
            }
        )

    peers = []
    for item in sorted(matched, key=lambda value: value["trade_value"], reverse=True)[:4]:
        previous_close = item["price"] - item["change"]
        percent = (item["change"] / previous_close * 100) if previous_close else 0
        peers.append(
            PeerStockQuote(
                symbol=item["symbol"],
                name=item["name"],
                industry=item["industry"],
                price=format_decimal(item["price"], 2),
                change=format_signed_decimal(item["change"], 2),
                change_percent=format_percent(percent),
            )
        )
    return peers


def _cached_dataset(cache_key: str, loader: Any) -> list[dict[str, Any]]:
    cached = _official_dataset_cache.get(cache_key)
    if cached and cached["expires_at"] > time.time():
        return cached["payload"]
    payload = loader()
    _official_dataset_cache[cache_key] = {
        "expires_at": time.time() + CACHE_TTL_SECONDS,
        "payload": payload,
    }
    return payload


def _fetch_openapi_rows(base_url: str, path: str) -> list[dict[str, Any]]:
    request = Request(
        f"{base_url}{path}",
        headers={
            "Accept": "application/json",
            "User-Agent": "aiStock/0.2 (+https://localhost)",
        },
    )
    try:
        with urlopen(request, timeout=12) as response:
            content = response.read().decode("utf-8-sig")
    except URLError as exc:
        raise RuntimeError(f"Official API request failed: {path}") from exc

    payload = json.loads(content)
    return payload if isinstance(payload, list) else []


def clean_text(value: Any) -> str:
    return str(value or "").strip()


def parse_number(value: Any) -> float | None:
    text = clean_text(value).replace(",", "")
    if not text or text in {"-", "--", "X", "除權息", "N/A"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def first_text(row: dict[str, Any], candidates: list[str]) -> str:
    for candidate in candidates:
        text = clean_text(row.get(candidate))
        if text:
            return text
    return ""


def industry_display(value: Any) -> str:
    text = clean_text(value)
    return INDUSTRY_NAMES.get(text, text)


def previous_close_from_change(price_value: Any, change_value: Any) -> float | None:
    price = parse_number(price_value)
    change = parse_number(change_value)
    if price is None or change is None:
        return None
    return price - change


def format_decimal(value: float | None, digits: int = 2) -> str:
    if value is None:
        return "-"
    return f"{value:.{digits}f}"


def format_signed_decimal(value: float | None, digits: int = 2) -> str:
    if value is None:
        return "-"
    return f"{value:+.{digits}f}"


def format_percent(value: float) -> str:
    return f"{value:+.2f}%"


def format_percent_from_close(price_value: Any, change_value: Any) -> str:
    price = parse_number(price_value)
    change = parse_number(change_value)
    if price is None or change is None:
        return "-"
    previous_close = price - change
    if not previous_close:
        return "-"
    return format_percent(change / previous_close * 100)


def format_integer(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{int(round(value)):,}"


def format_capital(value: Any) -> str:
    amount = parse_number(value)
    if amount is None:
        return clean_text(value) or "-"
    return f"{amount / 100_000_000:.1f} 億元"


def suffix_percent(value: Any) -> str:
    text = clean_text(value)
    if not text:
        return "-"
    return text if text.endswith("%") else f"{text}%"


def current_timestamp() -> str:
    return datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M")


def build_summary(name: str, change_percent: str, industry: str, market_label: str) -> str:
    change_text = change_percent if change_percent != "-" else "漲跌幅待補"
    return f"{name} 目前採用 {market_label} 官方資料整理，所屬產業為 {industry}，當日漲跌幅為 {change_text}。"
