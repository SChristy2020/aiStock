from app.ai.types import IntentResult
from app.schemas.chat import ChatRequest


INTENT_CONFIG = {
    "stock": IntentResult(key="stock", label="個股分析"),
    "sector": IntentResult(key="sector", label="類股分析"),
    "market": IntentResult(key="market", label="大盤分析"),
    "watchlist": IntentResult(key="watchlist", label="自選股摘要"),
    "news": IntentResult(key="news", label="新聞解讀"),
    "risk": IntentResult(key="risk", label="風險檢查"),
    "general": IntentResult(key="general", label="一般分析"),
}


def route_intent(request: ChatRequest) -> IntentResult:
    page_type = request.pageContext.pageType if request.pageContext else ""
    entity_type = request.pageContext.entityType if request.pageContext else ""
    question = request.question.lower()

    if any(keyword in request.question for keyword in ["風險", "停損", "避險", "回檔", "過熱"]):
        return INTENT_CONFIG["risk"]
    if page_type == "stock" or entity_type == "stock":
        return INTENT_CONFIG["stock"]
    if page_type == "sector" or entity_type == "sector":
        return INTENT_CONFIG["sector"]
    if page_type == "topic" or entity_type == "topic":
        return INTENT_CONFIG["sector"]
    if page_type == "watchlist" or "自選" in request.question:
        return INTENT_CONFIG["watchlist"]
    if page_type == "news" or "新聞" in request.question:
        return INTENT_CONFIG["news"]
    if page_type == "dashboard" or entity_type == "market":
        return INTENT_CONFIG["market"]
    if any(keyword in question for keyword in ["stock", "symbol"]) or any(char.isdigit() for char in question) and any(part.isdigit() and len(part) == 4 for part in question.replace("，", " ").replace(",", " ").split()):
        return INTENT_CONFIG["stock"]
    return INTENT_CONFIG["general"]
