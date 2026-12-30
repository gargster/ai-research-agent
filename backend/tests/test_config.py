"""Tests for configuration loading and validation."""

import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import PROJECT_DIR, Settings


@pytest.fixture(autouse=True)
def isolate_research_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep local environment settings out of tests."""
    for name in list(os.environ):
        if name.upper().startswith("RESEARCH_"):
            monkeypatch.delenv(name)


def test_defaults_work_without_credentials() -> None:
    settings = Settings(_env_file=None)

    assert settings.max_queries == 5
    assert settings.max_pages == 8
    assert settings.request_timeout_seconds == 20.0
    assert settings.max_response_bytes == 2_000_000
    assert settings.output_dir == PROJECT_DIR / "outputs"
    assert settings.llm_api_key is None
    assert settings.search_api_key is None


def test_environment_overrides_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RESEARCH_MAX_QUERIES", "3")
    monkeypatch.setenv("RESEARCH_OUTPUT_DIR", "custom-output")
    monkeypatch.setenv("RESEARCH_LLM_API_KEY", "test-key")
    settings = Settings(_env_file=None)

    assert settings.max_queries == 3
    assert settings.output_dir == Path("custom-output")
    assert settings.llm_api_key is not None
    assert settings.llm_api_key.get_secret_value() == "test-key"
    assert "test-key" not in repr(settings)


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("RESEARCH_MAX_QUERIES", "0"),
        ("RESEARCH_MAX_PAGES", "-1"),
        ("RESEARCH_REQUEST_TIMEOUT_SECONDS", "0"),
        ("RESEARCH_REQUEST_TIMEOUT_SECONDS", "nan"),
        ("RESEARCH_MAX_RESPONSE_BYTES", "invalid"),
    ],
)
def test_invalid_settings_are_rejected(
    monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_dotenv_is_loaded_and_environment_takes_precedence(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("RESEARCH_MAX_PAGES=4\n", encoding="utf-8")
    monkeypatch.setenv("RESEARCH_MAX_PAGES", "6")

    assert Settings(_env_file=env_file).max_pages == 6
    monkeypatch.delenv("RESEARCH_MAX_PAGES")
    assert Settings(_env_file=env_file).max_pages == 4
