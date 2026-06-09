from dataclasses import dataclass, field
from typing import Any

from app.schemas.common import StructuredSection, UsedContext


@dataclass
class IntentResult:
    key: str
    label: str


@dataclass
class ContextPacket:
    question: str
    used_context: UsedContext
    facts: list[str] = field(default_factory=list)
    structured_data: dict[str, Any] = field(default_factory=dict)


@dataclass
class PromptPayload:
    intent: IntentResult
    context: ContextPacket
    sections: list[str]
    prompt_text: str
    follow_ups: list[str]


@dataclass
class ProviderOutput:
    answer: dict[str, Any]
    sections: list[StructuredSection]
    follow_ups: list[str]
    provider_label: str = "unknown"
    provider_type: str = "provider"
    provider_detail: str = ""
