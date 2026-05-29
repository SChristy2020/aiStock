import json
import time
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

from fastapi import FastAPI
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
CACHE_TTL_SECONDS = 300
_home_cache: dict[str, Any] = {"expires_at": 0, "payload": None}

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
]

AI_SYMBOLS = ["2330", "2317", "2382", "6669", "3017", "3324", "2356", "3231", "2308"]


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


@app.post("/api/chat")
def create_chat(request: ChatRequest):
    return {
        "question": request.question,
        "answer": "AI 分析服務已收到你的問題。下一步可串接 LLM，並把即時行情、新聞與財報資料一起送進上下文。",
    }


def build_home_payload() -> dict[str, Any]:
    indices = fetch_twse_json("/exchangeReport/MI_INDEX")
    stocks = normalize_stocks(fetch_twse_json("/exchangeReport/STOCK_DAY_ALL"))
    volume_rank = normalize_stocks(fetch_twse_json("/exchangeReport/MI_INDEX20"))

    if not stocks:
        raise RuntimeError("TWSE stock payload is empty")

    index_stats = build_index_stats(indices)
    breadth_stats = build_breadth_stats(stocks)
    rankings = build_rankings(stocks, volume_rank)
    sectors = build_sectors(stocks)

    payload = {
        "marketSummary": build_market_summary(index_stats, breadth_stats, sectors),
        "marketStats": index_stats + breadth_stats,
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


def build_rankings(stocks: list[dict[str, Any]], volume_rank: list[dict[str, Any]]) -> dict[str, list[dict[str, str]]]:
    by_symbol = {stock["symbol"]: stock for stock in stocks}
    gainers = sorted(stocks, key=lambda stock: stock["changePercent"], reverse=True)[:5]
    losers = sorted(stocks, key=lambda stock: stock["changePercent"])[:5]
    volume = [by_symbol[item["symbol"]] for item in volume_rank if item["symbol"] in by_symbol][:5]
    if len(volume) < 5:
        volume = sorted(stocks, key=lambda stock: stock["volume"], reverse=True)[:5]

    strong_liquidity = sorted(
        [stock for stock in stocks if stock["changeAmount"] > 0],
        key=lambda stock: (stock["tradeValue"], stock["changePercent"]),
        reverse=True,
    )[:5]
    rebound = sorted(
        [stock for stock in stocks if stock["price"] < 80 and stock["changeAmount"] > 0],
        key=lambda stock: (stock["changePercent"], stock["volume"]),
        reverse=True,
    )[:5]
    ai_heat = sorted(
        [stock for stock in stocks if stock["symbol"] in AI_SYMBOLS],
        key=lambda stock: (stock["tradeValue"], stock["changePercent"]),
        reverse=True,
    )[:5]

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


def build_sectors(stocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_symbol = {stock["symbol"]: stock for stock in stocks}
    sectors = []
    for group in SECTOR_GROUPS:
        members = [by_symbol[symbol] for symbol in group["symbols"] if symbol in by_symbol]
        if not members:
            continue

        total_value = sum(member["tradeValue"] for member in members)
        weighted_change = sum(member["changePercent"] * member["tradeValue"] for member in members)
        change = weighted_change / total_value if total_value else average(member["changePercent"] for member in members)
        hot_stocks = sorted(members, key=lambda stock: stock["tradeValue"], reverse=True)[:2]
        sectors.append(
            {
                "name": group["name"],
                "change": round(change, 2),
                "volume": format_sector_volume(total_value),
                "hotStocks": [stock["symbol"] for stock in hot_stocks],
                "note": group["note"],
            }
        )
    return sorted(sectors, key=lambda sector: abs(sector["change"]), reverse=True)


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
    strongest = sectors[0] if sectors else {"name": "電子股", "change": 0}
    if up_item and down_item:
        market_tone = "偏多" if int(up_item["value"]) >= int(down_item["value"]) else "偏空"
        breadth_text = f"上市上漲 {up_item['value']} 家、下跌 {down_item['value']} 家，盤面{market_tone}"
    else:
        breadth_text = "市場廣度資料整理中"
    return (
        f"{main_index['label']}收在 {main_index['value']}，單日變動 {main_index['change']}。"
        f"{breadth_text}；類股中以{strongest['name']}波動最明顯，"
        "建議搭配成交值與族群輪動觀察短線風險。"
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
