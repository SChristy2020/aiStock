from app.ai.context_builder import build_context
from app.ai.intent_router import route_intent
from app.ai.prompt_composer import compose_prompt
from app.ai.providers.factory import build_chat_provider, build_fallback_provider
from app.ai.response_formatter import format_chat_response
from app.schemas.chat import ChatRequest, ChatResponse


def create_chat_response(request: ChatRequest) -> ChatResponse:
    intent = route_intent(request)
    context = build_context(request, intent)
    prompt_payload = compose_prompt(intent, context)
    provider = build_chat_provider()
    try:
        provider_output = provider.generate(prompt_payload)
    except Exception:
        provider_output = build_fallback_provider().generate(prompt_payload)
    return format_chat_response(intent, context, provider_output)
