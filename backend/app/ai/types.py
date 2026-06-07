from dataclasses import dataclass, field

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


@dataclass
class PromptPayload:
    intent: IntentResult
    context: ContextPacket
    sections: list[str]
    prompt_text: str
    follow_ups: list[str]


@dataclass
class ProviderOutput:
    answer: str
    sections: list[StructuredSection]
    follow_ups: list[str]
