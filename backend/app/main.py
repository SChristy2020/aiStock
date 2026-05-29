import json
import time
from typing import Any
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from datetime import datetime, timezone, timedelta

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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

TWSE_BASE_URL = "https://openapi.twse.com.tw/v1"
TWSE_WEB_BASE_URL = "https://www.twse.com.tw/rwd/zh"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=1d&interval=5m"
YAHOO_STOCK_CHART_URL_TEMPLATE = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.TW?range=1d&interval=5m"
CACHE_TTL_SECONDS = 300
_home_cache: dict[str, Any] = {"expires_at": 0, "payload": None}
_stock_detail_cache: dict[str, dict[str, Any]] = {}
TAIPEI_TZ = timezone(timedelta(hours=8))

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


class ChatRequest(BaseModel):
    question: str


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
        payload = fallback_home_payload(str(exc))

    _home_cache["payload"] = payload
    _home_cache["expires_at"] = time.time() + CACHE_TTL_SECONDS
    return payload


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


@app.post("/api/chat")
def create_chat(request: ChatRequest):
    return {
        "question": request.question,
        "answer": "AI 分析服務已收到你的問題。下一步可串接 LLM，並把即時行情、新聞與財報資料一起送進上下文。",
    }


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
        "candles": candles,
        "fundamentals": build_fundamental_items(company_profile, stock, latest_close),
        "chips": build_chip_items(stock),
        "technicals": build_technical_items(candles, previous_close),
        "news": build_stock_news_summary(symbol, name or symbol, change_percent),
        "aiAnalysis": build_ai_stock_analysis(name or symbol, stock, candles, change_percent),
    }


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

    previous_close = parse_number(meta.get("chartPreviousClose")) or previous_candle.get("close")
    change = (price - previous_close) if price is not None and previous_close else (stock.get("changeAmount") if stock else 0)
    change_percent = (change / previous_close * 100) if previous_close else (stock.get("changePercent") if stock else 0)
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
    capital = first_profile_value(profile, ["實收資本額", "資本額"])
    industry = first_profile_value(profile, ["產業別", "產業"])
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
    taiex_chart = build_taiex_chart(index_stats)
    highlight_stats = build_highlight_stats(sectors)

    payload = {
        "marketSummary": build_market_summary(index_stats, breadth_stats, sectors),
        "marketStats": index_stats + breadth_stats + highlight_stats,
        "taiexChart": taiex_chart,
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


def build_taiex_chart(index_stats: list[dict[str, str]]) -> dict[str, Any]:
    meta = {}
    try:
        yahoo_data = fetch_json_url(YAHOO_CHART_URL)
        twse_volume_data = fetch_json_url(f"{TWSE_WEB_BASE_URL}/afterTrading/MI_5MINS?response=json")
        meta = ((yahoo_data.get("chart", {}).get("result") or [{}])[0]).get("meta", {})
        points = merge_taiex_chart_points(yahoo_data, twse_volume_data)
    except Exception:
        points = []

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
