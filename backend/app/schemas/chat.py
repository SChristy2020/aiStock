from pydantic import BaseModel, Field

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
    question: str
    sessionId: str | None = None
    pageContext: PageContext | None = None
    entityContext: EntityContext | None = None
    userContext: UserContext | None = None


class ChatResponse(BaseModel):
    answer: str
    sections: list[StructuredSection] = Field(default_factory=list)
    followUps: list[str] = Field(default_factory=list)
    sources: list[SourceAttribution] = Field(default_factory=list)
    dataTimestamp: str
    usedContext: UsedContext
