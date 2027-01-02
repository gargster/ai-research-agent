"""Validated data passed between research workflow stages."""

from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
    TypeAdapter,
    model_validator,
)

NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
PositiveId = Annotated[int, Field(gt=0)]
SourceStatus = Literal["success", "failed"]
StepStatus = Literal["pending", "running", "completed", "failed", "skipped"]
RunStatus = Literal["completed", "incomplete", "failed"]

_http_url = TypeAdapter(HttpUrl)


def _validate_source_url(value: str) -> str:
    """Validate HTTP URLs while preserving the original destination string."""
    _http_url.validate_python(value)
    return value


SourceUrl = Annotated[NonEmptyText, AfterValidator(_validate_source_url)]


class ResearchSchema(BaseModel):
    """Common validation rules for workflow records."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class ResearchPlan(ResearchSchema):
    question: NonEmptyText
    topic: NonEmptyText
    dimensions: list[NonEmptyText] = Field(default_factory=list)
    queries: list[NonEmptyText] = Field(min_length=1)


class SearchResult(ResearchSchema):
    title: NonEmptyText
    url: SourceUrl
    snippet: str = ""
    queries: list[NonEmptyText] = Field(default_factory=list)


class Source(ResearchSchema):
    id: PositiveId
    title: NonEmptyText
    url: SourceUrl
    text: str = ""
    status: SourceStatus
    retrieved_at: AwareDatetime
    error: str | None = None

    @model_validator(mode="after")
    def require_text_on_success(self) -> "Source":
        if self.status == "success" and not self.text.strip():
            raise ValueError("Successful sources must contain extracted text")
        return self


class Evidence(ResearchSchema):
    id: PositiveId
    source_id: PositiveId
    claim: NonEmptyText
    excerpt: NonEmptyText


class Finding(ResearchSchema):
    text: NonEmptyText
    evidence_ids: list[PositiveId] = Field(min_length=1)


class Report(ResearchSchema):
    summary: NonEmptyText
    findings: list[Finding] = Field(default_factory=list)
    limitations: list[NonEmptyText] = Field(default_factory=list)


class StepRecord(ResearchSchema):
    name: NonEmptyText
    status: StepStatus
    started_at: AwareDatetime
    duration_seconds: float | None = Field(default=None, ge=0)
    error: str | None = None


class ResearchResult(ResearchSchema):
    question: NonEmptyText
    status: RunStatus
    plan: ResearchPlan | None = None
    sources: list[Source] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    report: Report | None = None
    steps: list[StepRecord] = Field(default_factory=list)
