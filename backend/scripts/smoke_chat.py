from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ai.chat_service import create_chat_response
from app.schemas.chat import ChatRequest, EntityContext, PageContext, UserContext


def build_request() -> ChatRequest:
    return ChatRequest(
        question="請分析 2330 現在的投資觀察重點",
        sessionId="demo-user",
        pageContext=PageContext(
            pageType="stock",
            entityType="stock",
            entityId="2330",
            sourceView="StockDetailView",
        ),
        entityContext=EntityContext(
            symbol="2330",
            name="台積電",
        ),
        userContext=UserContext(
            selectedSymbols=["2330"],
            watchlistIds=["default-watchlist"],
        ),
    )


def main() -> None:
    request = build_request()
    response = create_chat_response(request)

    print("=== Answer ===")
    print(response.answer)
    print()
    print("=== Used Context ===")
    print(response.usedContext.model_dump_json(indent=2))
    print()
    print("=== Follow Ups ===")
    for item in response.followUps:
        print(f"- {item}")


if __name__ == "__main__":
    main()
