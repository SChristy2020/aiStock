import csv
import json
import re
import time
from datetime import date, datetime, timedelta, timezone
from io import StringIO
from typing import Any
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
from app.api.stocks import router as stocks_router

app = FastAPI(title="AI Stock Backend", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(stocks_router)

TWSE_BASE_URL = "https://openapi.twse.com.tw/v1"
TWSE_SITE_BASE_URL = "https://www.twse.com.tw"
TWSE_WEB_BASE_URL = "https://www.twse.com.tw/rwd/zh"
TPEX_OPENAPI_BASE_URL = "https://www.tpex.org.tw/openapi/v1"
TPEX_WEB_BASE_URL = "https://www.tpex.org.tw/www/zh-tw"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=1d&interval=5m"
YAHOO_STOCK_CHART_URL_TEMPLATE = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.TW?range=1d&interval=5m"
CACHE_TTL_SECONDS = 300
_home_cache: dict[str, Any] = {"expires_at": 0, "payload": None}
_stock_detail_cache: dict[str, dict[str, Any]] = {}
TAIPEI_TZ = timezone(timedelta(hours=8))
TWSE_GROUP_INDEX_COLUMNS = {
    "taiex": "\u767c\u884c\u91cf\u52a0\u6b0a\u80a1\u50f9\u6307\u6578",
    "electronics": "\u96fb\u5b50\u985e\u6307\u6578",
    "finance": "\u91d1\u878d\u4fdd\u96aa\u985e\u6307\u6578",
    "semiconductor": "\u534a\u5c0e\u9ad4\u985e\u6307\u6578",
}
TPEX_INDEX_COLUMN = "\u6ac3\u8cb7\u6307\u6578"
TPEX_TIME_COLUMN = "\u6642 \u9593"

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
    "35": "綠能環保",
    "36": "數位雲端",
    "37": "運動休閒",
    "38": "居家生活",
    "91": "存託憑證",
}

INDUSTRY_NOTES = {
    "24": "半導體族群涵蓋晶圓代工、IC 設計與封測，是大盤電子權值核心。",
    "25": "電腦及週邊設備受 AI PC、伺服器與品牌需求牽動，量能變化值得追蹤。",
    "28": "電子零組件包含被動元件、PCB、連接器與電源鏈，常見題材輪動。",
    "17": "金融保險偏防守，受利率、匯率、股債評價與殖利率題材影響。",
    "15": "航運族群受運價、油價與全球景氣預期牽動，波動通常較大。",
    "22": "生技醫療重視個股題材、法說進度與新藥授權，族群資金延續性需觀察。",
    "14": "建材營造受政策、利率與推案進度影響，適合觀察低基期反彈。",
    "35": "綠能環保涵蓋再生能源、儲能與循環經濟題材，留意政策與訂單進度。",
    "36": "數位雲端受雲端服務、資安與 AI 應用需求影響，題材成長性較明顯。",
}

SECTOR_GROUPS = [
    {
        "name": "半導體",
        "symbols": ["2330", "2303", "2454", "3034", "2379", "3443", "3661"],
        "note": "以權值半導體與 IC 設計為核心，適合觀察大盤方向與電子股風向。",
    },
    {
        "name": "AI 伺服器",
        "symbols": ["2317", "2382", "3231", "6669", "2356", "3017", "3324"],
        "note": "伺服器、散熱與機構件是資金追蹤重點，短線波動通常較大。",
    },
    {
        "name": "電子零組件",
        "symbols": ["2327", "2308", "2474", "3037", "8046", "2368", "3533"],
        "note": "連接器、電源與被動元件輪動，量價同步時題材延續性較佳。",
    },
    {
        "name": "金融",
        "symbols": ["2881", "2882", "2883", "2884", "2885", "2886", "2891"],
        "note": "金融股偏防守，常受殖利率、匯率與壽險評價變化影響。",
    },
    {
        "name": "航運",
        "symbols": ["2603", "2609", "2615", "2637", "2618"],
        "note": "海運與航空受報價、油價與景氣預期牽動，適合搭配量能觀察。",
    },
    {
        "name": "生技",
        "symbols": ["6446", "4147", "1795", "4743", "1760", "4162"],
        "note": "生技股重視個股題材與法說進度，族群資金延續性需保守看待。",
    },
    {
        "name": "觀光",
        "symbols": ["2727", "5706", "2731", "2748", "2707"],
        "note": "消費、旅遊與餐飲需求是主要變數，旺季預期常帶來短線買盤。",
    },
    {
        "name": "營建",
        "symbols": ["2542", "2515", "2535", "2548", "2504"],
        "note": "營建族群受政策、利率與推案進度影響，適合觀察低基期反彈。",
    },
    {
        "name": "電力綠能",
        "symbols": ["1605", "1609", "1504", "1513", "6443", "6806"],
        "note": "電網、重電與儲能題材延續，留意量縮後的支撐位置。",
    },
    {
        "name": "面板",
        "symbols": ["2409", "3481", "6116", "4935", "3514"],
        "note": "面板族群受報價循環與庫存水位影響，常見低價股量能輪動。",
    },
    {
        "name": "鋼鐵",
        "symbols": ["2002", "2027", "2014", "2015", "2023"],
        "note": "鋼鐵股受原物料、報價與中國需求牽動，適合觀察景氣循環變化。",
    },
    {
        "name": "塑化",
        "symbols": ["1301", "1303", "1326", "6505", "1314"],
        "note": "塑化族群與油價、利差及終端需求連動，走勢多偏景氣循環。",
    },
    {
        "name": "汽車",
        "symbols": ["2201", "2204", "2206", "2227", "2231"],
        "note": "汽車與零組件受新車銷售、電動車題材與匯率變化影響。",
    },
    {
        "name": "食品",
        "symbols": ["1216", "1229", "1231", "1201", "1210"],
        "note": "食品股偏防守，常受原物料成本、通路與消費需求影響。",
    },
    {
        "name": "水泥",
        "symbols": ["1101", "1102", "1103", "1104"],
        "note": "水泥族群受基建需求、能源成本與中國市場景氣牽動。",
    },
    {
        "name": "紡織",
        "symbols": ["1402", "1476", "1440", "1455", "1414"],
        "note": "紡織股受品牌訂單、匯率與庫存循環影響，留意旺季拉貨動能。",
    },
    {
        "name": "電機機械",
        "symbols": ["1503", "1504", "1513", "1522", "1536"],
        "note": "電機機械受自動化、電力設備與設備投資週期帶動。",
    },
    {
        "name": "資訊服務",
        "symbols": ["2427", "2453", "3029", "5203", "6112"],
        "note": "資訊服務族群與雲端、資安、企業 IT 支出及 AI 應用需求相關。",
    },
]

RANKING_LIMIT = 20
AI_SYMBOLS = [
    "2330", "2317", "2382", "6669", "3017", "3324", "2356", "3231", "2308", "2376",
    "2377", "2383", "2449", "2454", "3035", "3037", "3045", "3231", "3443", "3653",
    "3661", "3711", "5269", "6239", "6274", "6415", "6446", "6669", "6805", "8210",
]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/home")
def home_snapshot():
    if _home_cache["payload"] and _home_cache["expires_at"] > time.time():
        return _home_cache["payload"]

    try:
        payload = build_home_payload()
    except Exception as exc:
        try:
            payload = build_closed_market_home_payload(datetime.now(TAIPEI_TZ), str(exc))
        except Exception:
            payload = fallback_home_payload(str(exc))

    _home_cache["payload"] = payload
    _home_cache["expires_at"] = time.time() + CACHE_TTL_SECONDS
    return payload


@app.get("/api/stocks/search")
def stock_search(q: str = ""):
    return {"results": build_stock_search_results(q)}


@app.get("/api/stocks/{symbol}")
def stock_detail(symbol: str):
    cleaned_symbol = clean_text(symbol).upper().replace(".TW", "")
    if not cleaned_symbol.isdigit() or len(cleaned_symbol) != 4:
        raise HTTPException(status_code=400, detail="symbol must be a 4 digit TWSE stock code")

    cache_key = cleaned_symbol
    cached = _stock_detail_cache.get(cache_key)
    if cached and cached["expires_at"] > time.time():
        return cached["payload"]

    try:
        payload = build_stock_detail_payload(cleaned_symbol)
    except Exception as exc:
        payload = fallback_stock_detail_payload(cleaned_symbol, str(exc))

    _stock_detail_cache[cache_key] = {
        "expires_at": time.time() + CACHE_TTL_SECONDS,
        "payload": payload,
    }
    return payload

def build_stock_detail_payload(symbol: str) -> dict[str, Any]:
    stocks = normalize_stocks(fetch_twse_json("/exchangeReport/STOCK_DAY_ALL"))
    stock = next((item for item in stocks if item["symbol"] == symbol), None)
    company_profile = find_company_profile(symbol)
    chart_payload = fetch_json_url(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}.TW?range=6mo&interval=1d",
        timeout=8,
    )
    candles = build_stock_candles(chart_payload)
    quote_data = build_stock_quote(symbol, stock, chart_payload, candles)
    name = stock.get("name") if stock else profile_value(company_profile, ["公司簡稱", "公司名稱", "Name"])
    latest_close = parse_number(quote_data.get("price"))
    previous_close = parse_number(quote_data.get("previousClose"))
    change_percent = parse_number(str(quote_data.get("changePercent", "")).replace("%", "")) or 0

    return {
        "symbol": symbol,
        "name": name or symbol,
        "market": "TWSE",
        "marketStatus": "延遲行情",
        "updatedAt": datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M"),
        "source": "TWSE OpenAPI + Yahoo Finance",
        "quote": quote_data,
        "profile": build_company_profile(company_profile, stock, name or symbol),
        "candles": candles,
        "fundamentals": build_fundamental_items(company_profile, stock, latest_close),
        "chips": build_chip_items(stock),
        "technicals": build_technical_items(candles, previous_close),
        "news": build_stock_news_summary(symbol, name or symbol, change_percent),
        "aiAnalysis": build_ai_stock_analysis(name or symbol, stock, candles, change_percent),
    }


def build_stock_search_results(query_text: str) -> list[dict[str, str]]:
    query_value = clean_text(query_text).lower()
    try:
        stocks = normalize_stocks(fetch_twse_json("/exchangeReport/STOCK_DAY_ALL"))
    except Exception:
        stocks = []

    if not query_value:
        preferred_symbols = {"2330", "2317", "2454", "2308", "2382", "2881", "2603", "0050"}
        selected = [stock for stock in stocks if stock["symbol"] in preferred_symbols]
        return [stock_search_card(stock, {}) for stock in selected[:8]] or fallback_stock_search_results()

    matched = [
        stock
        for stock in stocks
        if query_value in stock["symbol"].lower() or query_value in stock["name"].lower()
    ]
    matched = sorted(
        matched,
        key=lambda stock: (
            not stock["symbol"].startswith(query_value),
            not stock["name"].lower().startswith(query_value),
            -stock["tradeValue"],
        ),
    )[:12]

    profiles_by_symbol = {}
    if matched:
        try:
            profiles = fetch_twse_json("/opendata/t187ap03_L")
            for profile in profiles:
                symbol = clean_text(profile.get("公司代號"))
                if symbol:
                    profiles_by_symbol[symbol] = profile
        except Exception:
            profiles_by_symbol = {}

    return [stock_search_card(stock, profiles_by_symbol.get(stock["symbol"], {})) for stock in matched]


def stock_search_card(stock: dict[str, Any], profile: dict[str, Any]) -> dict[str, str]:
    industry_code = clean_text(profile.get("產業別"))
    return {
        "symbol": stock["symbol"],
        "name": stock["name"],
        "companyName": profile.get("公司名稱") or stock["name"],
        "market": "TWSE",
        "industry": industry_display(industry_code),
        "price": format_number(stock["price"], 2).rstrip("0").rstrip("."),
        "change": f"{stock['changeAmount']:+.2f}",
        "changePercent": format_percent(stock["changePercent"]),
    }


def fallback_stock_search_results() -> list[dict[str, str]]:
    return [
        {"symbol": "2330", "name": "台積電", "companyName": "台灣積體電路製造股份有限公司", "market": "TWSE", "industry": "半導體", "price": "-", "change": "-", "changePercent": "-"},
        {"symbol": "2317", "name": "鴻海", "companyName": "鴻海精密工業股份有限公司", "market": "TWSE", "industry": "電子零組件", "price": "-", "change": "-", "changePercent": "-"},
        {"symbol": "2454", "name": "聯發科", "companyName": "聯發科技股份有限公司", "market": "TWSE", "industry": "半導體", "price": "-", "change": "-", "changePercent": "-"},
        {"symbol": "2308", "name": "台達電", "companyName": "台達電子工業股份有限公司", "market": "TWSE", "industry": "電子零組件", "price": "-", "change": "-", "changePercent": "-"},
    ]


def build_company_profile(profile: dict[str, Any], stock: dict[str, Any] | None, name: str) -> dict[str, str]:
    industry_code = clean_text(profile.get("產業別"))
    return {
        "companyName": profile.get("公司名稱") or name,
        "shortName": profile.get("公司簡稱") or name,
        "industry": industry_display(industry_code),
        "business": profile.get("主要經營業務") or profile.get("主要產品") or "",
        "capital": format_capital(profile.get("實收資本額")),
        "establishedDate": format_compact_date(profile.get("成立日期")),
        "listedDate": format_compact_date(profile.get("上市日期") or profile.get("上櫃日期")),
        "chairman": profile.get("董事長") or "",
        "generalManager": profile.get("總經理") or "",
        "spokesperson": profile.get("發言人") or "",
        "website": profile.get("網址") or "",
        "address": profile.get("住址") or "",
        "tradeValue": f"{(stock.get('tradeValue', 0) / 100_000_000):,.1f} 億" if stock else "",
    }


def format_capital(value: Any) -> str:
    amount = parse_number(value)
    if amount is None:
        return clean_text(value)
    return f"{amount / 100_000_000:,.1f} 億"


def industry_display(value: Any) -> str:
    code = clean_text(value)
    if not code:
        return ""
    return INDUSTRY_NAMES.get(code, code)


def format_compact_date(value: Any) -> str:
    text = clean_text(value)
    if len(text) == 8 and text.isdigit():
        return f"{text[:4]}-{text[4:6]}-{text[6:8]}"
    return text


def find_company_profile(symbol: str) -> dict[str, Any]:
    for profile in fetch_twse_json("/opendata/t187ap03_L"):
        if symbol in {clean_text(value) for value in profile.values()}:
            return profile
    return {}


def profile_value(profile: dict[str, Any], candidates: list[str]) -> str:
    for key in candidates:
        value = clean_text(profile.get(key))
        if value:
            return value
    for key, value in profile.items():
        key_text = clean_text(key)
        if any(token in key_text for token in candidates):
            text = clean_text(value)
            if text:
                return text
    return ""


def build_stock_quote(
    symbol: str,
    stock: dict[str, Any] | None,
    chart_payload: dict[str, Any],
    candles: list[dict[str, Any]],
) -> dict[str, str]:
    result = (chart_payload.get("chart", {}).get("result") or [{}])[0]
    meta = result.get("meta", {})
    last_candle = candles[-1] if candles else {}
    previous_candle = candles[-2] if len(candles) > 1 else {}

    price = parse_number(meta.get("regularMarketPrice"))
    if price is None and stock:
        price = stock.get("price")
    if price is None:
        price = last_candle.get("close")

    meta_change = parse_number(meta.get("regularMarketChange"))
    meta_change_percent = parse_number(str(meta.get("regularMarketChangePercent", "")).replace("%", ""))
    stock_change = stock.get("changeAmount") if stock else None
    stock_change_percent = stock.get("changePercent") if stock else None

    previous_close = previous_candle.get("close") or parse_number(meta.get("chartPreviousClose")) or parse_number(meta.get("previousClose"))
    change = meta_change
    if change is None and price is not None and previous_close is not None:
        change = price - previous_close
    if change is None and stock_change is not None:
        change = stock_change
    if change is None:
        change = 0

    change_percent = meta_change_percent
    if change_percent is None:
        change_percent = (change / previous_close * 100) if previous_close else (stock_change_percent if stock_change_percent is not None else 0)
    high = last_candle.get("high") or parse_number(meta.get("regularMarketDayHigh"))
    low = last_candle.get("low") or parse_number(meta.get("regularMarketDayLow"))
    amplitude = ((high - low) / previous_close * 100) if high and low and previous_close else 0

    return {
        "price": format_number(price, 2).rstrip("0").rstrip("."),
        "change": f"{change:+.2f}" if change is not None else "-",
        "changePercent": format_percent(change_percent or 0),
        "open": format_number(last_candle.get("open"), 2).rstrip("0").rstrip("."),
        "high": format_number(high, 2).rstrip("0").rstrip("."),
        "low": format_number(low, 2).rstrip("0").rstrip("."),
        "volume": format_shares(stock.get("volume") if stock else last_candle.get("volume") or 0),
        "previousClose": format_number(previous_close, 2).rstrip("0").rstrip("."),
        "tradeValue": f"{(stock.get('tradeValue', 0) / 100_000_000):,.1f} 億" if stock else "-",
        "amplitude": format_percent(amplitude),
        "symbol": symbol,
    }


def build_stock_candles(payload: dict[str, Any]) -> list[dict[str, Any]]:
    result = payload.get("chart", {}).get("result") or []
    if not result:
        return []
    chart = result[0]
    timestamps = chart.get("timestamp") or []
    quote_data = (chart.get("indicators", {}).get("quote") or [{}])[0]
    opens = quote_data.get("open") or []
    highs = quote_data.get("high") or []
    lows = quote_data.get("low") or []
    closes = quote_data.get("close") or []
    volumes = quote_data.get("volume") or []

    candles = []
    for index, timestamp in enumerate(timestamps):
        values = [opens, highs, lows, closes]
        if any(index >= len(series) or series[index] is None for series in values):
            continue
        candles.append(
            {
                "date": datetime.fromtimestamp(timestamp, TAIPEI_TZ).strftime("%m/%d"),
                "open": round(float(opens[index]), 2),
                "high": round(float(highs[index]), 2),
                "low": round(float(lows[index]), 2),
                "close": round(float(closes[index]), 2),
                "volume": int(volumes[index] or 0) if index < len(volumes) else 0,
            }
        )
    return candles


def build_fundamental_items(
    profile: dict[str, Any],
    stock: dict[str, Any] | None,
    latest_close: float | None,
) -> list[dict[str, str]]:
    capital = format_capital(first_profile_value(profile, ["實收資本額", "資本額"]))
    industry = industry_display(first_profile_value(profile, ["產業別", "產業"]))
    chairman = first_profile_value(profile, ["董事長"])
    spokesperson = first_profile_value(profile, ["發言人"])
    trade_value = stock.get("tradeValue", 0) if stock else 0
    turnover_hint = "高流動性" if trade_value >= 1_000_000_000 else "一般流動性"

    return [
        {"label": "產業別", "value": industry or "上市公司"},
        {"label": "實收資本額", "value": capital or "-"},
        {"label": "董事長", "value": chairman or "-"},
        {"label": "發言人", "value": spokesperson or "-"},
        {"label": "成交值概況", "value": turnover_hint},
        {"label": "價格區間", "value": "高價股" if latest_close and latest_close >= 500 else "一般價位"},
    ]


def first_profile_value(profile: dict[str, Any], tokens: list[str]) -> str:
    for key, value in profile.items():
        if any(token in clean_text(key) for token in tokens):
            return clean_text(value)
    return ""


def build_chip_items(stock: dict[str, Any] | None) -> list[dict[str, str]]:
    volume = stock.get("volume", 0) if stock else 0
    trade_value = stock.get("tradeValue", 0) if stock else 0
    transaction = stock.get("transaction", 0) if stock else 0
    average_ticket = trade_value / transaction if transaction else 0
    activity = "量能放大" if volume >= 20_000_000 else "量能普通"
    liquidity = "主流資金關注" if trade_value >= 3_000_000_000 else "資金熱度中性"

    return [
        {"label": "成交量", "value": format_shares(volume)},
        {"label": "成交值", "value": f"{trade_value / 100_000_000:,.1f} 億"},
        {"label": "成交筆數", "value": f"{transaction:,.0f}"},
        {"label": "單筆均值", "value": f"{average_ticket:,.0f}"},
        {"label": "量能判讀", "value": activity},
        {"label": "資金熱度", "value": liquidity},
    ]


def build_technical_items(candles: list[dict[str, Any]], previous_close: float | None) -> list[dict[str, str]]:
    closes = [item["close"] for item in candles]
    ma5 = moving_average(closes, 5)
    ma20 = moving_average(closes, 20)
    ma60 = moving_average(closes, 60)
    latest = closes[-1] if closes else 0
    trend = "多方排列" if latest and latest >= ma5 >= ma20 else "區間整理"
    support = min((item["low"] for item in candles[-20:]), default=0)
    pressure = max((item["high"] for item in candles[-20:]), default=0)
    day_change = ((latest - previous_close) / previous_close * 100) if latest and previous_close else 0

    return [
        {"label": "MA5", "value": format_number(ma5, 2)},
        {"label": "MA20", "value": format_number(ma20, 2)},
        {"label": "MA60", "value": format_number(ma60, 2)},
        {"label": "短線型態", "value": trend},
        {"label": "20 日支撐", "value": format_number(support, 2)},
        {"label": "20 日壓力", "value": format_number(pressure, 2)},
        {"label": "當日漲跌", "value": format_percent(day_change)},
    ]


def moving_average(values: list[float], period: int) -> float:
    if not values:
        return 0
    sample = values[-period:]
    return sum(sample) / len(sample)


def build_stock_news_summary(symbol: str, name: str, change_percent: float) -> list[dict[str, str]]:
    tone = "上漲" if change_percent >= 0 else "下跌"
    today = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")
    return [
        {
            "type": "行情摘要",
            "date": today,
            "title": f"{name} 今日股價{tone} {format_percent(change_percent)}",
            "summary": "系統依據 TWSE 與 Yahoo Finance 行情資料產生摘要，實際投資前仍需搭配公司公告與法說資料交叉確認。",
        },
        {
            "type": "財報摘要",
            "date": today,
            "title": f"{symbol} 基本面追蹤",
            "summary": "目前頁面先呈現公司基本資料與量價推估，後續可接入 MOPS 財報、營收與法人說明會資料。",
        },
        {
            "type": "法說追蹤",
            "date": today,
            "title": "法說與重大訊息待串接",
            "summary": "保留法說會、重大訊息與新聞摘要區塊，方便後續接入公開資訊觀測站或新聞 API。",
        },
    ]


def build_ai_stock_analysis(
    name: str,
    stock: dict[str, Any] | None,
    candles: list[dict[str, Any]],
    change_percent: float,
) -> dict[str, Any]:
    closes = [item["close"] for item in candles]
    latest = closes[-1] if closes else 0
    ma20 = moving_average(closes, 20)
    volume = stock.get("volume", 0) if stock else 0
    is_strong = latest and ma20 and latest >= ma20 and change_percent >= 0
    rating = "偏多觀察" if is_strong else "中性觀察"
    volume_text = "量能活絡" if volume >= 20_000_000 else "量能尚可"
    trend_text = "站上月線" if latest and ma20 and latest >= ma20 else "仍在月線附近整理"

    return {
        "rating": rating,
        "summary": f"{name} 目前{trend_text}，今日漲跌幅 {format_percent(change_percent)}，{volume_text}。短線可觀察 20 日支撐與量能是否延續，並搭配基本面事件確認趨勢品質。",
        "tags": [rating, trend_text, volume_text],
    }


def fallback_stock_detail_payload(symbol: str, error: str) -> dict[str, Any]:
    return {
        "symbol": symbol,
        "name": symbol,
        "market": "TWSE",
        "marketStatus": "資料暫缺",
        "updatedAt": datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M"),
        "source": "fallback",
        "quote": {
            "price": "-",
            "change": "-",
            "changePercent": "-",
            "open": "-",
            "high": "-",
            "low": "-",
            "volume": "-",
            "previousClose": "-",
            "tradeValue": "-",
            "amplitude": "-",
        },
        "candles": [],
        "fundamentals": [{"label": "資料狀態", "value": "暫無資料"}],
        "chips": [{"label": "資料狀態", "value": "暫無資料"}],
        "technicals": [{"label": "資料狀態", "value": "暫無資料"}],
        "news": [
            {
                "type": "系統",
                "date": datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d"),
                "title": "資料讀取失敗",
                "summary": error,
            }
        ],
        "aiAnalysis": {
            "rating": "資料不足",
            "summary": "目前缺少行情與 K 線資料，暫不產生投資結論。",
            "tags": ["觀察"],
        },
    }


def build_home_payload() -> dict[str, Any]:
    now = datetime.now(TAIPEI_TZ)
    if is_weekend(now):
        return build_closed_market_home_payload(now)

    indices = fetch_twse_json("/exchangeReport/MI_INDEX")
    stocks = normalize_stocks(fetch_twse_json("/exchangeReport/STOCK_DAY_ALL"))
    volume_rank = normalize_stocks(fetch_twse_json("/exchangeReport/MI_INDEX20"))
    company_profiles = fetch_twse_json("/opendata/t187ap03_L")

    if not stocks:
        raise RuntimeError("TWSE stock payload is empty")

    index_stats = build_index_stats(indices)
    breadth_stats = build_breadth_stats(stocks)
    rankings = build_rankings(stocks, volume_rank)
    sectors = build_sectors(stocks, company_profiles)
    group_index_points = safe_fetch_twse_group_index_points(now.date())
    taiex_chart = build_taiex_chart(index_stats, group_index_points.get("taiex"))
    index_charts = build_index_charts(indices, taiex_chart, None, group_index_points)
    highlight_stats = build_highlight_stats(sectors)

    payload = {
        "marketSummary": build_market_summary(index_stats, breadth_stats, sectors),
        "marketStats": index_stats + breadth_stats + highlight_stats,
        "taiexChart": taiex_chart,
        "indexCharts": index_charts,
        "sectors": sectors,
        "rankingTabs": [
            {"key": "gainers", "label": "今日漲幅排行"},
            {"key": "losers", "label": "今日跌幅排行"},
            {"key": "volume", "label": "成交量排行"},
            {"key": "foreign", "label": "資金焦點"},
            {"key": "trust", "label": "低基期轉強"},
            {"key": "aiHeat", "label": "AI 熱度排行"},
        ],
        "rankings": rankings,
        "topics": build_topics(sectors),
        "source": {
            "name": "TWSE OpenAPI",
            "endpoints": [
                "/exchangeReport/MI_INDEX",
                "/exchangeReport/STOCK_DAY_ALL",
                "/exchangeReport/MI_INDEX20",
                "/opendata/t187ap03_L",
            ],
            "cachedSeconds": CACHE_TTL_SECONDS,
        },
    }
    return payload


def build_closed_market_home_payload(now: datetime, trigger_error: str | None = None) -> dict[str, Any]:
    last_error = trigger_error
    for trading_date in recent_trading_dates(previous_trading_date(now)):
        try:
            payload = fetch_after_trading_mi_index(trading_date)
            indices = build_after_trading_index_rows(payload)
            stock_rows = build_after_trading_stock_rows(payload)
            stocks = normalize_stocks(stock_rows)
            if not indices or not stocks:
                raise RuntimeError(f"TWSE afterTrading payload is empty: {trading_date:%Y%m%d}")
            break
        except Exception as exc:
            last_error = str(exc)
    else:
        raise RuntimeError(last_error or "TWSE afterTrading payload unavailable")

    company_profiles = safe_fetch_company_profiles()
    index_stats = build_index_stats(indices)
    breadth_stats = build_breadth_stats(stocks)
    rankings = build_rankings(stocks, [])
    sectors = build_sectors(stocks, company_profiles)
    highlight_stats = build_highlight_stats(sectors)
    group_index_points = safe_fetch_twse_group_index_points(trading_date)
    taiex_chart = build_closed_taiex_chart(indices, trading_date, breadth_stats, group_index_points.get("taiex"))
    index_charts = build_index_charts(indices, taiex_chart, trading_date, group_index_points)

    return {
        "marketSummary": build_closed_market_summary(trading_date, index_stats, breadth_stats, sectors),
        "marketStats": index_stats + breadth_stats + highlight_stats,
        "taiexChart": taiex_chart,
        "indexCharts": index_charts,
        "sectors": sectors,
        "rankingTabs": [
            {"key": "gainers", "label": "上一交易日漲幅"},
            {"key": "losers", "label": "上一交易日跌幅"},
            {"key": "volume", "label": "收盤成交量"},
            {"key": "foreign", "label": "資金焦點"},
            {"key": "trust", "label": "低基期轉強"},
            {"key": "aiHeat", "label": "AI 熱度排行"},
        ],
        "rankings": rankings,
        "topics": build_topics(sectors),
        "source": {
            "name": "休市中",
            "marketStatus": "closed",
            "tradingDate": trading_date.isoformat(),
            "endpoints": ["/afterTrading/MI_INDEX"],
            "note": f"今日休市，顯示上一個交易日 {format_trading_date_zh(trading_date)} 收盤資料。",
            "triggerError": trigger_error,
            "cachedSeconds": CACHE_TTL_SECONDS,
        },
    }


def is_weekend(value: datetime) -> bool:
    return value.weekday() >= 5


def previous_trading_date(value: datetime) -> date:
    candidate = value.date() - timedelta(days=1)
    while candidate.weekday() >= 5:
        candidate -= timedelta(days=1)
    return candidate


def recent_trading_dates(start_date: date, limit: int = 10) -> list[date]:
    dates = []
    candidate = start_date
    while len(dates) < limit:
        if candidate.weekday() < 5:
            dates.append(candidate)
        candidate -= timedelta(days=1)
    return dates


def fetch_after_trading_mi_index(trading_date: date) -> dict[str, Any]:
    date_text = trading_date.strftime("%Y%m%d")
    return fetch_json_url(f"{TWSE_WEB_BASE_URL}/afterTrading/MI_INDEX?date={date_text}&type=ALL&response=json")


def fetch_tpex_index_rows() -> list[dict[str, Any]]:
    payload = fetch_json_url(f"{TPEX_OPENAPI_BASE_URL}/tpex_index")
    return payload if isinstance(payload, list) else []


def fetch_twse_group_index_rows(trading_date: date | None = None) -> list[dict[str, Any]]:
    date_query = f"&date={trading_date:%Y%m%d}" if trading_date else ""
    content = fetch_text_url(
        f"{TWSE_SITE_BASE_URL}/exchangeReport/MI_5MINS_INDEX?response=csv{date_query}",
        timeout=15,
    )
    reader = csv.reader(StringIO(content))
    header: list[str] | None = None
    rows: list[dict[str, Any]] = []
    for values in reader:
        cleaned_values = [clean_csv_cell(value) for value in values]
        if not any(cleaned_values):
            continue
        if cleaned_values[0] == "\u6642\u9593":
            header = cleaned_values
            continue
        if not header or not is_intraday_time(cleaned_values[0]):
            continue
        rows.append({field: cleaned_values[index] if index < len(cleaned_values) else "" for index, field in enumerate(header)})
    return rows


def fetch_tpex_intraday_index_rows(trading_date: date) -> list[dict[str, Any]]:
    date_text = quote(f"{trading_date:%Y/%m/%d}", safe="")
    payload = fetch_json_url(f"{TPEX_WEB_BASE_URL}/indexInfo/miIndex?date={date_text}&response=json", timeout=15)
    tables = payload.get("tables") if isinstance(payload, dict) else []
    table = tables[0] if tables else {}
    fields = [clean_text(field) for field in table.get("fields", [])]
    rows: list[dict[str, Any]] = []
    for values in table.get("data", []):
        if not isinstance(values, list):
            continue
        rows.append({field: values[index] if index < len(values) else "" for index, field in enumerate(fields)})
    return rows


def safe_fetch_twse_group_index_points(trading_date: date | None = None) -> dict[str, list[dict[str, Any]]]:
    try:
        rows = fetch_twse_group_index_rows(trading_date)
    except Exception:
        return {}
    return {
        key: build_sampled_intraday_points(rows, "\u6642\u9593", column_name)
        for key, column_name in TWSE_GROUP_INDEX_COLUMNS.items()
    }


def safe_fetch_tpex_intraday_index_points(trading_date: date | None = None) -> list[dict[str, Any]]:
    if not trading_date:
        return []
    try:
        rows = fetch_tpex_intraday_index_rows(trading_date)
    except Exception:
        return []
    return build_sampled_intraday_points(rows, TPEX_TIME_COLUMN, TPEX_INDEX_COLUMN)


def build_sampled_intraday_points(
    rows: list[dict[str, Any]],
    time_field: str,
    value_field: str,
) -> list[dict[str, Any]]:
    points = []
    for row in rows:
        time_label = clean_csv_cell(row.get(time_field))
        if not is_sampled_intraday_time(time_label):
            continue
        value = parse_number(row.get(value_field))
        if value is None:
            continue
        points.append(
            {
                "time": time_label[:5],
                "value": round(value, 2),
                "volume": 0,
            }
        )
    return dedupe_chart_points(points)


def is_intraday_time(value: Any) -> bool:
    try:
        hour, minute, second = [int(part) for part in clean_csv_cell(value).split(":")]
    except ValueError:
        return False
    return 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59


def is_sampled_intraday_time(value: Any) -> bool:
    try:
        hour, minute, second = [int(part) for part in clean_csv_cell(value).split(":")]
    except ValueError:
        return False
    return 9 <= hour <= 13 and second == 0 and minute % 5 == 0


def clean_csv_cell(value: Any) -> str:
    text = clean_text(value)
    if text.startswith("="):
        text = text[1:]
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        text = text[1:-1]
    return text.strip()


def build_after_trading_index_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    table = find_twse_table(payload, "價格指數(臺灣證券交易所)", ["指數", "收盤指數"])
    rows = table_rows(table)
    index_rows = []
    for row in rows:
        percent = signed_number(row.get("漲跌(+/-)"), row.get("漲跌百分比(%)"))
        points = signed_number(row.get("漲跌(+/-)"), row.get("漲跌點數"))
        index_rows.append(
            {
                "指數": clean_text(row.get("指數")),
                "收盤指數": clean_text(row.get("收盤指數")),
                "漲跌": sign_text(row.get("漲跌(+/-)")),
                "漲跌點數": f"{points:+.2f}" if points is not None else "-",
                "漲跌百分比": f"{percent:+.2f}" if percent is not None else "-",
            }
        )
    return index_rows


def build_after_trading_stock_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    table = find_twse_table(payload, "每日收盤行情", ["證券代號", "收盤價", "漲跌價差"])
    rows = table_rows(table)
    stock_rows = []
    for row in rows:
        change = signed_number(row.get("漲跌(+/-)"), row.get("漲跌價差"))
        stock_rows.append(
            {
                "Code": clean_text(row.get("證券代號")),
                "Name": clean_text(row.get("證券名稱")),
                "ClosingPrice": clean_text(row.get("收盤價")),
                "Change": f"{change:+.2f}" if change is not None else "-",
                "TradeVolume": clean_text(row.get("成交股數")),
                "TradeValue": clean_text(row.get("成交金額")),
                "Transaction": clean_text(row.get("成交筆數")),
            }
        )
    return stock_rows


def find_twse_table(payload: dict[str, Any], title_keyword: str, required_fields: list[str]) -> dict[str, Any]:
    for table in payload.get("tables", []):
        title = clean_text(table.get("title"))
        fields = [clean_text(field) for field in table.get("fields", [])]
        if title_keyword in title and all(field in fields for field in required_fields):
            return table
    raise RuntimeError(f"TWSE afterTrading table not found: {title_keyword}")


def table_rows(table: dict[str, Any]) -> list[dict[str, Any]]:
    fields = [clean_text(field) for field in table.get("fields", [])]
    rows = []
    for values in table.get("data", []):
        if not isinstance(values, list):
            continue
        rows.append({field: values[index] if index < len(values) else "" for index, field in enumerate(fields)})
    return rows


def signed_number(sign_value: Any, number_value: Any) -> float | None:
    number = parse_number(number_value)
    if number is None:
        return None
    sign = sign_text(sign_value)
    if sign == "-":
        return -abs(number)
    if sign == "+":
        return abs(number)
    return number


def sign_text(value: Any) -> str:
    text = strip_tags(value)
    if "-" in text or "－" in text:
        return "-"
    if "+" in text or "＋" in text:
        return "+"
    return text


def strip_tags(value: Any) -> str:
    return re.sub(r"<[^>]*>", "", clean_text(value)).strip()


def safe_fetch_company_profiles() -> list[dict[str, Any]]:
    try:
        return fetch_twse_json("/opendata/t187ap03_L")
    except Exception:
        return []


def build_index_charts(
    index_rows: list[dict[str, Any]],
    taiex_chart: dict[str, Any],
    trading_date: date | None = None,
    group_index_points: dict[str, list[dict[str, Any]]] | None = None,
) -> list[dict[str, Any]]:
    points_by_key = group_index_points or {}
    charts = [
        with_chart_key(taiex_chart, "taiex"),
        safe_build_tpex_index_chart(trading_date, safe_fetch_tpex_intraday_index_points(trading_date)),
        build_twse_index_chart(index_rows, "金融保險類指數", "金融保險指數", "finance", points_by_key.get("finance")),
        build_twse_index_chart(index_rows, "電子工業類指數", "電子類股指數", "electronics", points_by_key.get("electronics")),
        build_twse_index_chart(index_rows, "半導體類指數", "半導體指數", "semiconductor", points_by_key.get("semiconductor")),
    ]
    return [chart for chart in charts if chart]


def with_chart_key(chart: dict[str, Any], key: str) -> dict[str, Any]:
    return {**chart, "key": key}


def build_twse_index_chart(
    index_rows: list[dict[str, Any]],
    source_name: str,
    title: str,
    key: str,
    points: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    row = find_index_row(index_rows, source_name)
    if not row:
        return None

    current_value = parse_number(row.get("收盤指數"))
    percent = parse_index_percent(row)
    change = parse_index_point_change(row, current_value, percent)
    previous_close = (current_value - change) if current_value is not None else 0

    return {
        "key": key,
        "title": title,
        "current": format_number(current_value, 2),
        "change": f"{change:+.2f}",
        "changePercent": format_percent(percent),
        "previousClose": round(previous_close, 2) if previous_close else 0,
        "tradeValue": "TWSE",
        "points": points or build_close_move_points(previous_close, current_value),
        "source": f"TWSE index {source_name}",
    }


def parse_index_percent(row: dict[str, Any]) -> float:
    percent = parse_number(row.get("漲跌百分比")) or parse_number(row.get("漲跌百分比(%)")) or 0
    sign = sign_text(row.get("漲跌"))
    if sign == "-":
        return -abs(percent)
    if sign == "+":
        return abs(percent)
    return percent


def parse_index_point_change(row: dict[str, Any], current_value: float | None, percent: float) -> float:
    point_change = parse_number(row.get("漲跌點數"))
    if point_change is not None:
        sign = sign_text(row.get("漲跌"))
        if sign == "-":
            return -abs(point_change)
        if sign == "+":
            return abs(point_change)
        return point_change
    if current_value is None or percent == -100:
        return 0
    previous_close = current_value / (1 + percent / 100) if percent else current_value
    return current_value - previous_close


def safe_build_tpex_index_chart(
    trading_date: date | None = None,
    intraday_points: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    try:
        rows = fetch_tpex_index_rows()
        return build_tpex_index_chart(rows, trading_date, intraday_points)
    except Exception:
        return None


def build_tpex_index_chart(
    rows: list[dict[str, Any]],
    trading_date: date | None = None,
    intraday_points: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    if not rows:
        return None

    target = trading_date.strftime("%Y%m%d") if trading_date else ""
    row = next((item for item in rows if clean_text(item.get("Date")) == target), None) if target else None
    row = row or rows[-1]
    current_value = parse_number(row.get("Close"))
    change = parse_number(row.get("Change")) or 0
    previous_close = (current_value - change) if current_value is not None else 0
    percent = (change / previous_close * 100) if previous_close else 0

    return {
        "key": "tpex",
        "title": "上櫃指數",
        "current": format_number(current_value, 2),
        "change": f"{change:+.2f}",
        "changePercent": format_percent(percent),
        "previousClose": round(previous_close, 2) if previous_close else 0,
        "tradeValue": format_tpex_date(row.get("Date")),
        "points": intraday_points or build_tpex_index_points(rows, row),
        "source": "TPEx indexInfo/miIndex + OpenAPI /tpex_index",
    }


def build_tpex_index_points(rows: list[dict[str, Any]], current_row: dict[str, Any]) -> list[dict[str, Any]]:
    current_date = clean_text(current_row.get("Date"))
    current_index = next((index for index, row in enumerate(rows) if clean_text(row.get("Date")) == current_date), len(rows) - 1)
    sample = rows[max(0, current_index - 4): current_index + 1]
    points = [
        {
            "time": format_tpex_short_date(row.get("Date")),
            "value": parse_number(row.get("Close")) or 0,
            "volume": 0,
        }
        for row in sample
    ]
    return points or fallback_taiex_points(parse_number(current_row.get("Close")) or 0)


def format_tpex_date(value: Any) -> str:
    text = clean_text(value)
    if len(text) != 8:
        return "TPEx"
    return f"{text[:4]}-{text[4:6]}-{text[6:]}"


def format_tpex_short_date(value: Any) -> str:
    text = clean_text(value)
    if len(text) != 8:
        return text or "-"
    return f"{text[4:6]}/{text[6:]}"


def build_closed_taiex_chart(
    index_rows: list[dict[str, Any]],
    trading_date: date,
    breadth_stats: list[dict[str, str]],
    points: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    row = find_index_row(index_rows, "發行量加權股價指數") or {}
    current_value = parse_number(row.get("收盤指數"))
    change = parse_number(row.get("漲跌點數")) or 0
    change_percent = parse_number(row.get("漲跌百分比")) or 0
    previous_close = (current_value - change) if current_value is not None else 0
    trade_value_item = next((item for item in breadth_stats if item["label"] == "上市成交值"), None)

    return {
        "title": "加權指數",
        "current": format_number(current_value, 2),
        "change": f"{change:+.2f}",
        "changePercent": format_percent(change_percent),
        "previousClose": round(previous_close, 2) if previous_close else 0,
        "tradeValue": trade_value_item["value"] if trade_value_item else "-",
        "points": points or build_close_move_points(previous_close, current_value),
        "source": f"TWSE afterTrading MI_INDEX {trading_date:%Y-%m-%d}",
    }


def build_closed_market_summary(
    trading_date: date,
    index_stats: list[dict[str, str]],
    breadth_stats: list[dict[str, str]],
    sectors: list[dict[str, Any]],
) -> str:
    base_summary = build_market_summary(index_stats, breadth_stats, sectors)
    return f"今日休市中，儀表板顯示上一個交易日（{format_trading_date_zh(trading_date)}）收盤資料。{base_summary}"


def format_trading_date_zh(value: date) -> str:
    weekday_names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    return f"{value:%Y-%m-%d} {weekday_names[value.weekday()]}"


def fetch_twse_json(path: str) -> list[dict[str, Any]]:
    request = Request(
        f"{TWSE_BASE_URL}{path}",
        headers={
            "Accept": "application/json",
            "User-Agent": "aiStock/0.2 (+https://localhost)",
        },
    )
    try:
        with urlopen(request, timeout=12) as response:
            content = response.read().decode("utf-8-sig")
    except URLError as exc:
        raise RuntimeError(f"TWSE request failed: {path}") from exc

    data = json.loads(content)
    return data if isinstance(data, list) else []


def fetch_json_url(url: str, referer: str | None = None, timeout: int = 12) -> Any:
    headers = {
        "Accept": "application/json,text/plain,*/*",
        "User-Agent": "Mozilla/5.0 aiStock/0.2",
    }
    if referer:
        headers["Referer"] = referer
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            content = response.read().decode("utf-8-sig")
    except URLError as exc:
        raise RuntimeError(f"JSON request failed: {url}") from exc
    return json.loads(content)


def fetch_text_url(url: str, referer: str | None = None, timeout: int = 12) -> str:
    headers = {
        "Accept": "text/csv,text/plain,*/*",
        "User-Agent": "Mozilla/5.0 aiStock/0.2",
    }
    if referer:
        headers["Referer"] = referer
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            content = response.read()
    except URLError as exc:
        raise RuntimeError(f"Text request failed: {url}") from exc
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp950")


def normalize_stocks(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    stocks = []
    for row in rows:
        symbol = clean_text(row.get("Code"))
        if not symbol.isdigit() or len(symbol) != 4 or symbol.startswith("0"):
            continue

        price = parse_number(row.get("ClosingPrice"))
        change_amount = parse_number(row.get("Change"))
        if price is None or change_amount is None:
            continue

        previous_price = price - change_amount
        change_percent = (change_amount / previous_price * 100) if previous_price else 0
        stocks.append(
            {
                "symbol": symbol,
                "name": clean_text(row.get("Name")),
                "price": price,
                "changeAmount": change_amount,
                "changePercent": change_percent,
                "volume": parse_number(row.get("TradeVolume")) or 0,
                "tradeValue": parse_number(row.get("TradeValue")) or 0,
                "transaction": parse_number(row.get("Transaction")) or 0,
            }
        )
    return stocks


def build_index_stats(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    targets = [
        ("發行量加權股價指數", "加權指數"),
    ]
    stats = []
    for index_name, label in targets:
        row = find_index_row(rows, index_name)
        if not row:
            continue
        sign = clean_text(row.get("漲跌"))
        percent = parse_number(row.get("漲跌百分比")) or 0
        if sign == "-":
            percent = -abs(percent)
        elif sign == "+":
            percent = abs(percent)
        stats.append(
            {
                "label": label,
                "value": format_number(parse_number(row.get("收盤指數")), 2),
                "change": format_percent(percent),
                "changeClass": "up" if percent >= 0 else "down",
            }
        )
    return stats


def find_index_row(rows: list[dict[str, Any]], name: str) -> dict[str, Any] | None:
    for row in rows:
        if clean_text(row.get("指數")) == name:
            return row
    return None


def build_breadth_stats(stocks: list[dict[str, Any]]) -> list[dict[str, str]]:
    up_count = sum(1 for stock in stocks if stock["changeAmount"] > 0)
    down_count = sum(1 for stock in stocks if stock["changeAmount"] < 0)
    flat_count = max(len(stocks) - up_count - down_count, 0)
    trade_volume = sum(stock["volume"] for stock in stocks)
    trade_value = sum(stock["tradeValue"] for stock in stocks)
    trade_value_100m = trade_value / 100_000_000

    return [
        {
            "label": "上市成交值",
            "value": f"{trade_value_100m:,.0f} 億",
            "change": "真實成交",
            "changeClass": "up",
        },
        {
            "label": "上市成交量",
            "value": format_shares(trade_volume),
            "change": "真實成交",
            "changeClass": "up",
        },
        {
            "label": "上漲家數",
            "value": str(up_count),
            "change": f"{up_count / len(stocks) * 100:.1f}%",
            "changeClass": "up",
        },
        {
            "label": "下跌家數",
            "value": str(down_count),
            "change": f"{down_count / len(stocks) * 100:.1f}%",
            "changeClass": "down",
        },
        {
            "label": "平盤家數",
            "value": str(flat_count),
            "change": f"{flat_count / len(stocks) * 100:.1f}%",
            "changeClass": "up",
        },
    ]


def build_highlight_stats(sectors: list[dict[str, Any]]) -> list[dict[str, str]]:
    if not sectors:
        return []
    strongest = sectors[0]
    return [
        {
            "label": "波動最明顯",
            "value": strongest["name"],
            "change": format_percent(strongest["change"]),
            "changeClass": "up" if strongest["change"] >= 0 else "down",
        }
    ]


def build_taiex_chart(
    index_stats: list[dict[str, str]],
    official_points: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    meta = {}
    points = official_points or []
    try:
        yahoo_data = fetch_json_url(YAHOO_CHART_URL)
        twse_volume_data = fetch_json_url(f"{TWSE_WEB_BASE_URL}/afterTrading/MI_5MINS?response=json")
        meta = ((yahoo_data.get("chart", {}).get("result") or [{}])[0]).get("meta", {})
        if not points:
            points = merge_taiex_chart_points(yahoo_data, twse_volume_data)
    except Exception:
        pass

    current_stat = index_stats[0] if index_stats else {}
    current_value = parse_number(meta.get("regularMarketPrice")) or (points[-1]["value"] if points else None)
    previous_close = parse_number(meta.get("chartPreviousClose")) or parse_number(meta.get("previousClose"))
    if previous_close is None:
        current_value = current_value or parse_number(current_stat.get("value"))
        if points and current_value is not None:
            change_percent = parse_number(str(current_stat.get("change", "")).replace("%", ""))
            if change_percent is not None and change_percent != -100:
                previous_close = current_value / (1 + change_percent / 100)

    if not points:
        points = fallback_taiex_points(current_value or 0)

    first_value = previous_close or points[0]["value"]
    change = (current_value - first_value) if current_value is not None else 0
    change_percent = (change / first_value * 100) if first_value else 0
    total_trade_value = latest_trade_value_100m()

    return {
        "title": "加權指數",
        "current": format_number(current_value, 2),
        "change": f"{change:+.2f}",
        "changePercent": format_percent(change_percent),
        "previousClose": round(first_value, 2),
        "tradeValue": f"{total_trade_value:,.0f} 億" if total_trade_value else "-",
        "points": points,
        "source": "Yahoo Finance ^TWII + TWSE MI_5MINS",
    }


def merge_taiex_chart_points(yahoo_data: dict[str, Any], twse_volume_data: dict[str, Any]) -> list[dict[str, Any]]:
    result = yahoo_data.get("chart", {}).get("result") or []
    if not result:
        return []

    chart = result[0]
    timestamps = chart.get("timestamp") or []
    quote = (chart.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote.get("close") or []
    volumes_by_time = build_intraday_volume_buckets(twse_volume_data)

    points = []
    for timestamp, close in zip(timestamps, closes):
        if close is None:
            continue
        time_label = datetime.fromtimestamp(timestamp, TAIPEI_TZ).strftime("%H:%M")
        if time_label < "09:00" or time_label > "13:35":
            continue
        points.append(
            {
                "time": time_label,
                "value": round(float(close), 2),
                "volume": volumes_by_time.get(time_label, 0),
            }
        )
    return dedupe_chart_points(points)


def build_intraday_volume_buckets(payload: dict[str, Any]) -> dict[str, int]:
    rows = payload.get("data") if isinstance(payload, dict) else []
    if not rows:
        return {}

    cumulative_by_bucket: dict[str, float] = {}
    for row in rows:
        if len(row) < 7:
            continue
        time_label = clean_text(row[0])[:5]
        bucket = floor_time_to_5_minutes(time_label)
        cumulative = parse_number(row[6])
        if bucket and cumulative is not None:
            cumulative_by_bucket[bucket] = cumulative

    volumes: dict[str, int] = {}
    previous = 0
    for bucket in sorted(cumulative_by_bucket):
        current = cumulative_by_bucket[bucket]
        volumes[bucket] = max(int(current - previous), 0)
        previous = current
    return volumes


def floor_time_to_5_minutes(time_label: str) -> str | None:
    try:
        hour, minute = [int(part) for part in time_label.split(":")]
    except ValueError:
        return None
    minute = minute - (minute % 5)
    return f"{hour:02d}:{minute:02d}"


def dedupe_chart_points(points: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_time = {point["time"]: point for point in points}
    return [by_time[key] for key in sorted(by_time)]


def fallback_taiex_points(current_value: float) -> list[dict[str, Any]]:
    if current_value <= 0:
        current_value = 0
    times = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"]
    return [
        {"time": time_label, "value": round(current_value, 2), "volume": 0}
        for time_label in times
    ]


def build_close_move_points(previous_close: float | None, current_value: float | None) -> list[dict[str, Any]]:
    if previous_close and current_value is not None:
        return [
            {"time": "\u524d\u6536", "value": round(previous_close, 2), "volume": 0},
            {"time": "\u6536\u76e4", "value": round(current_value, 2), "volume": 0},
        ]
    return fallback_taiex_points(current_value or 0)


def latest_trade_value_100m() -> float | None:
    try:
        payload = fetch_json_url(f"{TWSE_WEB_BASE_URL}/afterTrading/MI_5MINS?response=json")
    except Exception:
        return None
    rows = payload.get("data") if isinstance(payload, dict) else []
    if not rows:
        return None
    value_million = parse_number(rows[-1][7]) if len(rows[-1]) > 7 else None
    return value_million / 100 if value_million is not None else None


def build_rankings(stocks: list[dict[str, Any]], volume_rank: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    by_symbol = {stock["symbol"]: stock for stock in stocks}
    gainers = sorted(stocks, key=lambda stock: stock["changePercent"], reverse=True)[:RANKING_LIMIT]
    losers = sorted(stocks, key=lambda stock: stock["changePercent"])[:RANKING_LIMIT]
    volume = [by_symbol[item["symbol"]] for item in volume_rank if item["symbol"] in by_symbol][:RANKING_LIMIT]
    if len(volume) < RANKING_LIMIT:
        volume = sorted(stocks, key=lambda stock: stock["volume"], reverse=True)[:RANKING_LIMIT]

    strong_liquidity = sorted(
        [stock for stock in stocks if stock["changeAmount"] > 0],
        key=lambda stock: (stock["tradeValue"], stock["changePercent"]),
        reverse=True,
    )[:RANKING_LIMIT]
    rebound = sorted(
        [stock for stock in stocks if stock["price"] < 80 and stock["changeAmount"] > 0],
        key=lambda stock: (stock["changePercent"], stock["volume"]),
        reverse=True,
    )[:RANKING_LIMIT]
    ai_heat = sorted(
        [stock for stock in stocks if stock["symbol"] in AI_SYMBOLS],
        key=lambda stock: (stock["tradeValue"], stock["changePercent"]),
        reverse=True,
    )[:RANKING_LIMIT]
    if len(ai_heat) < RANKING_LIMIT:
        existing_symbols = {stock["symbol"] for stock in ai_heat}
        ai_heat.extend(
            stock
            for stock in sorted(stocks, key=lambda item: item["tradeValue"], reverse=True)
            if stock["symbol"] not in existing_symbols
        )
        ai_heat = ai_heat[:RANKING_LIMIT]

    return {
        "gainers": [stock_card(stock, f"漲幅 {format_percent(stock['changePercent'])}，短線買盤偏強") for stock in gainers],
        "losers": [stock_card(stock, f"跌幅 {format_percent(stock['changePercent'])}，留意停損與支撐") for stock in losers],
        "volume": [stock_card(stock, f"成交量 {format_shares(stock['volume'])}，市場關注度高") for stock in volume],
        "foreign": [stock_card(stock, "高成交值且收紅，列為資金焦點觀察") for stock in strong_liquidity],
        "trust": [stock_card(stock, "低價轉強且量能放大，適合追蹤延續性") for stock in rebound],
        "aiHeat": [stock_card(stock, "AI 供應鏈代表股，搭配成交值排序") for stock in ai_heat],
    }


def stock_card(stock: dict[str, Any], reason: str) -> dict[str, str]:
    return {
        "symbol": stock["symbol"],
        "name": stock["name"],
        "price": format_number(stock["price"], 2).rstrip("0").rstrip("."),
        "change": format_percent(stock["changePercent"]),
        "reason": reason,
    }


def build_sectors(stocks: list[dict[str, Any]], company_profiles: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    by_symbol = {stock["symbol"]: stock for stock in stocks}
    official_groups = build_official_industry_groups(company_profiles or [], by_symbol)
    if official_groups:
        return build_official_sectors(official_groups)

    trend_cache: dict[str, list[dict[str, Any]]] = {}
    sectors = []
    for group in SECTOR_GROUPS:
        members = [by_symbol[symbol] for symbol in group["symbols"] if symbol in by_symbol]
        if not members:
            continue

        total_value = sum(member["tradeValue"] for member in members)
        weighted_change = sum(member["changePercent"] * member["tradeValue"] for member in members)
        change = weighted_change / total_value if total_value else average(member["changePercent"] for member in members)
        hot_stocks = sorted(members, key=lambda stock: stock["tradeValue"], reverse=True)[:2]
        trend = build_sector_trend(hot_stocks, trend_cache)
        sectors.append(
            {
                "name": group["name"],
                "change": round(change, 2),
                "volume": format_sector_volume(total_value),
                "hotStocks": [stock["symbol"] for stock in hot_stocks],
                "note": group["note"],
                "trend": trend or fallback_sector_trend(change),
            }
        )
    return sorted(sectors, key=lambda sector: sector["change"], reverse=True)


def build_official_industry_groups(
    company_profiles: list[dict[str, Any]],
    by_symbol: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for profile in company_profiles:
        symbol = clean_text(profile.get("公司代號"))
        industry_code = clean_text(profile.get("產業別"))
        stock = by_symbol.get(symbol)
        if stock and industry_code:
            groups.setdefault(industry_code, []).append(stock)

    official_groups = []
    for industry_code, members in groups.items():
        if members:
            official_groups.append(
                {
                    "code": industry_code,
                    "name": INDUSTRY_NAMES.get(industry_code, f"產業 {industry_code}"),
                    "members": members,
                }
            )
    return official_groups


def build_official_sectors(groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    trend_cache: dict[str, list[dict[str, Any]]] = {}
    sectors = []
    for group in groups:
        members = group["members"]
        total_value = sum(member["tradeValue"] for member in members)
        weighted_change = sum(member["changePercent"] * member["tradeValue"] for member in members)
        change = weighted_change / total_value if total_value else average(member["changePercent"] for member in members)
        hot_stocks = sorted(members, key=lambda stock: stock["tradeValue"], reverse=True)[:2]
        trend = build_sector_trend(hot_stocks[:1], trend_cache)
        sectors.append(
            {
                "name": group["name"],
                "change": round(change, 2),
                "volume": format_sector_volume(total_value),
                "hotStocks": [stock["symbol"] for stock in hot_stocks],
                "note": build_industry_note(group["code"], group["name"], len(members)),
                "trend": trend or fallback_sector_trend(change),
                "stockCount": len(members),
            }
        )
    return sorted(sectors, key=lambda sector: sector["change"], reverse=True)


def build_industry_note(industry_code: str, industry_name: str, stock_count: int) -> str:
    if industry_code in INDUSTRY_NOTES:
        return INDUSTRY_NOTES[industry_code]
    return f"{industry_name}共有 {stock_count} 檔上市股票，依今日成交值加權計算族群漲跌。"


def build_sector_trend(
    hot_stocks: list[dict[str, Any]],
    trend_cache: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    trend_by_time: dict[str, list[float]] = {}
    for stock in hot_stocks:
        symbol = stock["symbol"]
        if symbol not in trend_cache:
            trend_cache[symbol] = fetch_stock_intraday_trend(symbol)
        for point in trend_cache[symbol]:
            trend_by_time.setdefault(point["time"], []).append(point["value"])

    return [
        {"time": time_label, "value": round(average(values), 3)}
        for time_label, values in sorted(trend_by_time.items())
        if values
    ]


def fetch_stock_intraday_trend(symbol: str) -> list[dict[str, Any]]:
    url = YAHOO_STOCK_CHART_URL_TEMPLATE.format(symbol=quote(symbol))
    try:
        payload = fetch_json_url(url, timeout=5)
    except Exception:
        return []

    result = payload.get("chart", {}).get("result") or []
    if not result:
        return []

    chart = result[0]
    meta = chart.get("meta", {})
    previous_close = parse_number(meta.get("chartPreviousClose")) or parse_number(meta.get("previousClose"))
    timestamps = chart.get("timestamp") or []
    quote_data = (chart.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote_data.get("close") or []

    if not previous_close:
        return []

    points = []
    for timestamp, close in zip(timestamps, closes):
        if close is None:
            continue
        time_label = datetime.fromtimestamp(timestamp, TAIPEI_TZ).strftime("%H:%M")
        if time_label < "09:00" or time_label > "13:35":
            continue
        change_percent = (float(close) - previous_close) / previous_close * 100
        points.append({"time": time_label, "value": round(change_percent, 3)})
    return dedupe_chart_points(points)


def fallback_sector_trend(change: float) -> list[dict[str, Any]]:
    times = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30"]
    return [
        {"time": time_label, "value": round(change * (index + 1) / len(times), 3)}
        for index, time_label in enumerate(times)
    ]


def build_topics(sectors: list[dict[str, Any]]) -> list[str]:
    sector_topics = [sector["name"] for sector in sorted(sectors, key=lambda item: item["change"], reverse=True)[:4]]
    base_topics = ["AI 伺服器", "台積電供應鏈", "散熱族群", "高股息 ETF", "電力 / 重電", "半導體設備"]
    topics = []
    for topic in sector_topics + base_topics:
        if topic not in topics:
            topics.append(topic)
    return topics[:7]


def build_market_summary(
    index_stats: list[dict[str, str]],
    breadth_stats: list[dict[str, str]],
    sectors: list[dict[str, Any]],
) -> str:
    main_index = index_stats[0] if index_stats else {"label": "加權指數", "value": "-", "change": "-"}
    up_item = next((item for item in breadth_stats if item["label"] == "上漲家數"), None)
    down_item = next((item for item in breadth_stats if item["label"] == "下跌家數"), None)
    if up_item and down_item:
        market_tone = "偏多" if int(up_item["value"]) >= int(down_item["value"]) else "偏空"
        breadth_text = f"上市上漲 {up_item['value']} 家、下跌 {down_item['value']} 家，盤面{market_tone}"
    else:
        breadth_text = "市場廣度資料整理中"
    return (
        f"{main_index['label']}收在 {main_index['value']}，單日變動 {main_index['change']}。"
        f"{breadth_text}。"
    )


def fallback_home_payload(error: str) -> dict[str, Any]:
    return {
        "marketSummary": "目前無法即時取得 TWSE 資料，先顯示備援市場摘要。請稍後重新整理以取得最新行情。",
        "marketStats": [
            {"label": "加權指數", "value": "-", "change": "資料讀取中", "changeClass": "down"},
            {"label": "上市成交值", "value": "-", "change": "真實成交", "changeClass": "down"},
            {"label": "上市成交量", "value": "-", "change": "真實成交", "changeClass": "down"},
            {"label": "上漲家數", "value": "-", "change": "暫無", "changeClass": "up"},
            {"label": "下跌家數", "value": "-", "change": "暫無", "changeClass": "down"},
            {"label": "平盤家數", "value": "-", "change": "暫無", "changeClass": "up"},
            {"label": "波動最明顯", "value": "-", "change": "暫無", "changeClass": "up"},
        ],
        "taiexChart": {
            "title": "加權指數",
            "current": "-",
            "change": "-",
            "changePercent": "-",
            "previousClose": 0,
            "tradeValue": "-",
            "points": fallback_taiex_points(0),
            "source": "fallback",
        },
        "indexCharts": [
            {
                "key": "taiex",
                "title": "加權指數",
                "current": "-",
                "change": "-",
                "changePercent": "-",
                "previousClose": 0,
                "tradeValue": "-",
                "points": fallback_taiex_points(0),
                "source": "fallback",
            },
            {
                "key": "tpex",
                "title": "上櫃指數",
                "current": "-",
                "change": "-",
                "changePercent": "-",
                "previousClose": 0,
                "tradeValue": "-",
                "points": fallback_taiex_points(0),
                "source": "fallback",
            },
            {
                "key": "electronics",
                "title": "電子類股指數",
                "current": "-",
                "change": "-",
                "changePercent": "-",
                "previousClose": 0,
                "tradeValue": "-",
                "points": fallback_taiex_points(0),
                "source": "fallback",
            },
            {
                "key": "finance",
                "title": "金融保險指數",
                "current": "-",
                "change": "-",
                "changePercent": "-",
                "previousClose": 0,
                "tradeValue": "-",
                "points": fallback_taiex_points(0),
                "source": "fallback",
            },
            {
                "key": "semiconductor",
                "title": "半導體指數",
                "current": "-",
                "change": "-",
                "changePercent": "-",
                "previousClose": 0,
                "tradeValue": "-",
                "points": fallback_taiex_points(0),
                "source": "fallback",
            },
        ],
        "sectors": [
            {"name": "半導體", "change": 0, "volume": "-", "hotStocks": ["2330", "2454"], "note": "等待 TWSE 行情資料更新。"},
            {"name": "AI 伺服器", "change": 0, "volume": "-", "hotStocks": ["2382", "6669"], "note": "等待 TWSE 行情資料更新。"},
        ],
        "rankingTabs": [
            {"key": "gainers", "label": "今日漲幅排行"},
            {"key": "losers", "label": "今日跌幅排行"},
            {"key": "volume", "label": "成交量排行"},
            {"key": "foreign", "label": "資金焦點"},
            {"key": "trust", "label": "低基期轉強"},
            {"key": "aiHeat", "label": "AI 熱度排行"},
        ],
        "rankings": {key: [] for key in ["gainers", "losers", "volume", "foreign", "trust", "aiHeat"]},
        "topics": ["AI 伺服器", "台積電供應鏈", "半導體設備"],
        "source": {"name": "fallback", "error": error, "cachedSeconds": CACHE_TTL_SECONDS},
    }


def clean_text(value: Any) -> str:
    return str(value or "").strip()


def parse_number(value: Any) -> float | None:
    text = clean_text(value).replace(",", "")
    if not text or text in {"-", "--", "X"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def format_number(value: float | None, digits: int = 0) -> str:
    if value is None:
        return "-"
    return f"{value:,.{digits}f}"


def format_percent(value: float) -> str:
    return f"{value:+.2f}%"


def format_shares(value: float) -> str:
    lots = value / 1000
    if lots >= 10_000:
        return f"{lots / 10_000:.1f} 萬張"
    return f"{lots:,.0f} 張"


def format_sector_volume(value: float) -> str:
    value_100m = value / 100_000_000
    return f"{value_100m:+.0f} 億"


def average(values: Any) -> float:
    items = list(values)
    return sum(items) / len(items) if items else 0
