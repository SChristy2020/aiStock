from app.ai.context_builder import build_context
from app.ai.intent_router import route_intent
from app.ai.prompt_composer import compose_prompt
from app.ai.providers.mock_provider import MockChatProvider
from app.ai.response_formatter import format_chat_response
from app.schemas.chat import ChatRequest, ChatResponse

provider = MockChatProvider()


def create_chat_response(request: ChatRequest) -> ChatResponse:
    intent = route_intent(request)
    context = build_context(request, intent)
    prompt_payload = compose_prompt(intent, context)
    provider_output = provider.generate(prompt_payload)
    return format_chat_response(intent, context, provider_output)
