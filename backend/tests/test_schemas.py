"""Tests for shared research contracts."""

import subprocess
import sys
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import (
    Evidence,
    Finding,
    Report,
    ResearchPlan,
    ResearchResult,
    SearchResult,
    Source,
    StepRecord,
)


def test_completed_result_round_trips_through_json() -> None:
    now = datetime.now(timezone.utc)
    result = ResearchResult(
        question="Compare coding assistants",
        status="completed",
        plan=ResearchPlan(
            question="Compare coding assistants",
            topic="Coding assistants",
            dimensions=["Editor support"],
            queries=["assistant editor documentation"],
        ),
        sources=[
            Source(
                id=1,
                title="Documentation",
                url="https://example.com/docs",
                text="The assistant supports editors.",
                status="success",
                retrieved_at=now,
            )
        ],
        evidence=[
            Evidence(
                id=1,
                source_id=1,
                claim="The assistant supports editors.",
                excerpt="The assistant supports editors.",
            )
        ],
        report=Report(
            summary="Editor support is documented.",
            findings=[Finding(text="The assistant supports editors.", evidence_ids=[1])],
            limitations=["One source reviewed."],
        ),
        steps=[StepRecord(name="read", status="completed", started_at=now, duration_seconds=0.5)],
    )

    restored = ResearchResult.model_validate_json(result.model_dump_json())
    assert restored == result
    assert restored.sources[0].url == "https://example.com/docs"


def test_failed_result_keeps_optional_fields_empty() -> None:
    now = datetime.now(timezone.utc)
    result = ResearchResult(
        question="What changed?",
        status="failed",
        sources=[Source(id=1, title="Unavailable", url="https://example.com", status="failed",
                        retrieved_at=now, error="Timeout")],
        steps=[StepRecord(name="read", status="failed", started_at=now, error="Timeout")],
    )

    restored = ResearchResult.model_validate_json(result.model_dump_json())
    assert restored.plan is None
    assert restored.report is None
    assert restored.sources[0].error == "Timeout"
    assert restored.steps[0].duration_seconds is None
    assert ResearchResult(question="What changed?", status="incomplete").evidence == []


@pytest.mark.parametrize("question", ["", "   "])
def test_empty_questions_are_rejected(question: str) -> None:
    with pytest.raises(ValidationError):
        ResearchResult(question=question, status="completed")


@pytest.mark.parametrize(
    ("model", "data"),
    [
        (ResearchResult, {"question": "Question", "status": "unknown"}),
        (ResearchPlan, {"question": "Question", "topic": "Topic", "queries": []}),
        (Evidence, {"id": 1, "source_id": 0, "claim": "Claim", "excerpt": "Text"}),
        (Evidence, {"id": 1, "source_id": 1, "claim": "Claim"}),
        (Finding, {"text": "Finding", "evidence_ids": []}),
        (SearchResult, {"title": "Title", "url": "not-a-url"}),
        (SearchResult, {"title": "Title", "url": "ftp://example.com/file"}),
        (ResearchResult, {"question": "Question", "status": "failed", "unexpected": True}),
    ],
)
def test_invalid_contracts_are_rejected(model: type, data: dict) -> None:
    with pytest.raises(ValidationError):
        model.model_validate(data)


def test_source_requires_aware_timestamp_and_text_on_success() -> None:
    data = {"id": 1, "title": "Title", "url": "https://example.com", "status": "success"}
    with pytest.raises(ValidationError):
        Source(**data, text="Text", retrieved_at=datetime(2026, 1, 1))
    with pytest.raises(ValidationError):
        Source(**data, text="   ", retrieved_at=datetime.now(timezone.utc))


@pytest.mark.parametrize("duration", [-1, float("nan"), float("inf")])
def test_invalid_step_durations_are_rejected(duration: float) -> None:
    with pytest.raises(ValidationError):
        StepRecord(name="read", status="completed", started_at=datetime.now(timezone.utc),
                   duration_seconds=duration)


def test_schemas_do_not_import_web_or_database_frameworks() -> None:
    subprocess.run(
        [sys.executable, "-c", "import sys; import app.schemas; "
         "assert 'fastapi' not in sys.modules; assert 'sqlalchemy' not in sys.modules"],
        check=True,
    )
