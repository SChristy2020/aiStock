import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.ai.providers.base import BaseChatProvider
from app.ai.types import PromptPayload, ProviderOutput
from app.config import AISettings
from app.schemas.common import StructuredSection


class OpenAIChatProvider(BaseChatProvider):
    def __init__(self, settings: AISettings) -> None:
        self.settings = settings

    def generate(self, payload: PromptPayload) -> ProviderOutput:
        if not self.settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")

        request_payload = {
            "model": self.settings.openai_model,
            "input": [
                {
                    "role": "developer",
                    "content": (
                        "You are a financial analysis assistant for a Taiwan stock app. "
                        "Use only the supplied context. Never invent numbers. "
                        "Never provide absolute buy or sell instructions. "
                        "The first sentence of answer.lead must directly answer the user's question "
                        "with a cautious, positive judgment before explaining evidence. "
                        "Use softened wording such as suitable, relatively suitable, risk is high, "
                        "or better to wait; avoid words like must buy, must sell, guaranteed, or definitely enter. "
                        "If data is incomplete, say what is missing."
                    ),
                },
                {
                    "role": "user",
                    "content": payload.prompt_text,
                },
            ],
            "temperature": self.settings.openai_temperature,
            "max_output_tokens": self.settings.openai_max_output_tokens,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "stock_chat_response",
                    "strict": True,
                    "schema": _response_schema(),
                }
            },
        }

        raw_response = _post_json(
            self.settings.openai_base_url,
            request_payload,
            api_key=self.settings.openai_api_key,
            timeout_seconds=self.settings.openai_timeout_seconds,
        )
        parsed = _parse_output_text_json(raw_response)
        return ProviderOutput(
            answer=parsed["answer"],
            sections=[
                StructuredSection(title=item["title"], content=item["content"])
                for item in parsed["sections"]
            ],
            follow_ups=parsed.get("follow_ups", payload.follow_ups),
            provider_label="OpenAI Responses API",
            provider_type="provider",
            provider_detail=f"model:{self.settings.openai_model}",
        )


def _post_json(url: str, payload: dict, *, api_key: str, timeout_seconds: int) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"OpenAI API request failed: {exc.code} {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"OpenAI API network error: {exc.reason}") from exc


def _parse_output_text_json(response_payload: dict) -> dict:
    output_text = response_payload.get("output_text")
    if not output_text:
        output_items = response_payload.get("output") or []
        for item in output_items:
            if item.get("type") != "message":
                continue
            for content in item.get("content") or []:
                if content.get("type") == "output_text" and content.get("text"):
                    output_text = content["text"]
                    break
            if output_text:
                break
    if not output_text:
        raise RuntimeError("OpenAI response did not include output_text")
    try:
        parsed = json.loads(output_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("OpenAI response output_text was not valid JSON") from exc

    if not isinstance(parsed, dict):
        raise RuntimeError("OpenAI response JSON root must be an object")
    answer = parsed.get("answer")
    if not isinstance(answer, dict):
        raise RuntimeError("OpenAI response JSON missing answer")
    if not isinstance(parsed.get("sections"), list):
        raise RuntimeError("OpenAI response JSON missing sections")

    lead = str(answer.get("lead", "")).strip()
    highlights = answer.get("highlights", [])
    summary_lines = answer.get("summaryLines", [])
    if not isinstance(highlights, list):
        highlights = []
    if not isinstance(summary_lines, list):
        summary_lines = []
    parsed["answer"] = {
        "lead": lead,
        "highlights": [
            {
                "label": str(item.get("label", "")).strip(),
                "value": str(item.get("value", "")).strip(),
                "tone": str(item.get("tone", "neutral")).strip() or "neutral",
            }
            for item in highlights
            if isinstance(item, dict) and str(item.get("label", "")).strip() and str(item.get("value", "")).strip()
        ],
        "summaryLines": [str(item).strip() for item in summary_lines if str(item).strip()],
    }

    normalized_sections = []
    for item in parsed["sections"]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        content = str(item.get("content", "")).strip()
        if title and content:
            normalized_sections.append({"title": title, "content": content})
    parsed["sections"] = normalized_sections

    follow_ups = parsed.get("follow_ups", [])
    if not isinstance(follow_ups, list):
        follow_ups = []
    parsed["follow_ups"] = [str(item).strip() for item in follow_ups if str(item).strip()]
    return parsed


def _response_schema() -> dict:
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "answer": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "lead": {"type": "string"},
                    "highlights": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "additionalProperties": False,
                            "properties": {
                                "label": {"type": "string"},
                                "value": {"type": "string"},
                                "tone": {"type": "string"},
                            },
                            "required": ["label", "value", "tone"],
                        },
                    },
                    "summaryLines": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
                "required": ["lead", "highlights", "summaryLines"],
            },
            "sections": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "title": {"type": "string"},
                        "content": {"type": "string"},
                    },
                    "required": ["title", "content"],
                },
            },
            "follow_ups": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        "required": ["answer", "sections", "follow_ups"],
    }
