from datetime import datetime, timedelta, timezone

from app.ai.types import ContextPacket, IntentResult, ProviderOutput
from app.schemas.chat import ChatAnswer, ChatAnswerHighlight, ChatCard, ChatIntent, ChatResponse
from app.schemas.common import SourceAttribution

TAIPEI_TZ = timezone(timedelta(hours=8))
DISCLAIMER_TEXT = "此內容為資訊整理與分析輔助，非買賣建議。"


def format_chat_response(intent: IntentResult, context: ContextPacket, provider_output: ProviderOutput) -> ChatResponse:
    stock_context = context.structured_data.get("stock_context") or {}
    data_timestamp = stock_context.get("data_time") or datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d %H:%M")
    lead = _ensure_direct_lead(context.question, provider_output.answer.get("lead", ""))
    cards = [ChatCard(title=section.title, content=_soften_investment_language(section.content)) for section in provider_output.sections]
    stock_sources = [SourceAttribution(**source) for source in stock_context.get("sources", [])]
    sources = stock_sources or [
        SourceAttribution(label="Internal structured data", type="internal", detail="market / stock / watchlist context"),
    ]
    sources.append(
        SourceAttribution(
            label=provider_output.provider_label,
            type=provider_output.provider_type,
            detail=provider_output.provider_detail,
        )
    )
    return ChatResponse(
        intent=ChatIntent(key=intent.key, label=intent.label),
        answer=ChatAnswer(
            lead=lead,
            highlights=[
                ChatAnswerHighlight(
                    label=_soften_investment_language(item.get("label", "")),
                    value=_soften_investment_language(item.get("value", "")),
                    tone=item.get("tone", "neutral"),
                )
                for item in provider_output.answer.get("highlights", [])
                if item.get("label") and item.get("value")
            ],
            summaryLines=[
                _soften_investment_language(item)
                for item in provider_output.answer.get("summaryLines", [])
                if isinstance(item, str) and item.strip()
            ],
        ),
        cards=cards,
        sections=[
            type(section)(title=section.title, content=_soften_investment_language(section.content))
            for section in provider_output.sections
        ],
        followUpQuestions=provider_output.follow_ups,
        followUps=provider_output.follow_ups,
        sources=sources,
        dataTime=data_timestamp,
        dataTimestamp=data_timestamp,
        disclaimer=DISCLAIMER_TEXT,
        usedContext=context.used_context,
    )


def _ensure_direct_lead(question: str, lead: str) -> str:
    clean_lead = _soften_investment_language(lead).strip()
    if not clean_lead:
        clean_lead = "目前資料仍需搭配風險控管一起判斷。"

    first_sentence = clean_lead.split("。", 1)[0]
    if _starts_with_direct_judgment(first_sentence):
        return clean_lead

    if _asks_entry_question(question):
        return f"目前偏適合小部位分批觀察入場，但仍要控制追價風險。{clean_lead}"
    if _asks_exit_question(question):
        return f"若已持有，較適合先依停利停損規則觀察，不需要用絕對賣出方式處理。{clean_lead}"
    if _asks_direction_question(question):
        return f"目前較適合先採中性偏謹慎的判斷。{clean_lead}"

    return clean_lead


def _starts_with_direct_judgment(text: str) -> bool:
    direct_phrases = (
        "適合",
        "偏適合",
        "較適合",
        "目前適合",
        "目前偏適合",
        "目前較適合",
        "暫不適合",
        "不太適合",
        "建議等待",
        "較建議等待",
        "風險偏高",
        "可以",
        "不建議",
    )
    return text.strip().startswith(direct_phrases)


def _asks_entry_question(question: str) -> bool:
    return any(keyword in question for keyword in ["入場", "進場", "買", "追", "加碼", "布局"])


def _asks_exit_question(question: str) -> bool:
    return any(keyword in question for keyword in ["賣", "出場", "停利", "停損", "減碼"])


def _asks_direction_question(question: str) -> bool:
    return any(keyword in question for keyword in ["適合", "能不能", "可不可以", "可以嗎", "好嗎", "怎麼看"])


def _soften_investment_language(text: str) -> str:
    softened = str(text or "")
    replacements = {
        "一定要入場的說法不適合": "不適合用絕對語氣要求入場",
        "一定要進場的說法不適合": "不適合用絕對語氣要求進場",
        "一定要買的說法不適合": "不適合用絕對語氣要求買進",
        "一定要入場": "偏適合觀察入場",
        "一定要進場": "偏適合觀察進場",
        "一定要買": "偏適合分批觀察",
        "一定買": "偏適合分批觀察",
        "必買": "偏適合分批觀察",
        "必賣": "較適合依風險規則調整",
        "一定賣": "較適合依風險規則調整",
        "一定要賣": "較適合依風險規則調整",
        "保證獲利": "仍需留意風險",
        "穩賺": "仍需留意風險",
    }
    for source, target in replacements.items():
        softened = softened.replace(source, target)
    return softened
