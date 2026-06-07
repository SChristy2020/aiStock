from pydantic import BaseModel, Field


class StructuredSection(BaseModel):
    title: str
    content: str


class SourceAttribution(BaseModel):
    label: str
    type: str = "internal"
    detail: str = ""


class UsedContext(BaseModel):
    page_type: str | None = None
    entity_type: str | None = None
    entity_id: str | None = None
    source_view: str | None = None
    selected_symbols: list[str] = Field(default_factory=list)
    selected_filters: list[str] = Field(default_factory=list)
    selected_news_ids: list[str] = Field(default_factory=list)
