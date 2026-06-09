from pydantic import BaseModel, Field, model_validator

from app.schemas.common import SourceAttribution, StructuredSection, UsedContext


class PageContext(BaseModel):
    pageType: str | None = None
    entityType: str | None = None
    entityId: str | None = None
    sourceView: str | None = None


class EntityContext(BaseModel):
    symbol: str | None = None
    name: str | None = None
    details: dict[str, str] = Field(default_factory=dict)


class UserContext(BaseModel):
    selectedSymbols: list[str] = Field(default_factory=list)
    selectedFilters: list[str] = Field(default_factory=list)
    selectedNewsIds: list[str] = Field(default_factory=list)
    watchlistIds: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    question: str = ""
    message: str | None = None
    sessionId: str | None = None
    userId: str | None = None
    symbol: str | None = None
    pageContext: PageContext | None = None
    entityContext: EntityContext | None = None
    userContext: UserContext | None = None

    @model_validator(mode="after")
    def normalize_fields(self) -> "ChatRequest":
        normalized_question = (self.question or self.message or "").strip()
        if not normalized_question:
            raise ValueError("question or message is required")
        self.question = normalized_question
        self.message = self.message or normalized_question

        if self.symbol:
            if self.entityContext is None:
                self.entityContext = EntityContext(symbol=self.symbol)
            elif not self.entityContext.symbol:
                self.entityContext.symbol = self.symbol

        return self


class ChatIntent(BaseModel):
    key: str
    label: str


class ChatAnswerHighlight(BaseModel):
    label: str
    value: str
    tone: str = "neutral"


class ChatAnswer(BaseModel):
    lead: str = ""
    highlights: list[ChatAnswerHighlight] = Field(default_factory=list)
    summaryLines: list[str] = Field(default_factory=list)


class ChatCard(BaseModel):
    title: str
    content: str


class ChatResponse(BaseModel):
    intent: ChatIntent
    answer: ChatAnswer
    cards: list[ChatCard] = Field(default_factory=list)
    sections: list[StructuredSection] = Field(default_factory=list)
    followUpQuestions: list[str] = Field(default_factory=list)
    followUps: list[str] = Field(default_factory=list)
    sources: list[SourceAttribution] = Field(default_factory=list)
    dataTime: str
    dataTimestamp: str
    disclaimer: str
    usedContext: UsedContext
