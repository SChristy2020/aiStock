from fastapi import APIRouter

from app.ai.chat_service import create_chat_response
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])


@router.post("/api/ai/chat", response_model=ChatResponse)
def create_ai_chat(request: ChatRequest) -> ChatResponse:
    return create_chat_response(request)
