"""Configuration for the research agent."""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Load settings from environment variables and the backend .env file."""

    model_config = SettingsConfigDict(
        env_prefix="RESEARCH_",
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        str_strip_whitespace=True,
    )

    # Provider choices are initial defaults for the future adapters.
    llm_provider: str = Field(default="openai", min_length=1)
    llm_model: str | None = None
    llm_api_key: SecretStr | None = None
    search_provider: str = Field(default="brave", min_length=1)
    search_api_key: SecretStr | None = None

    max_queries: int = Field(default=5, gt=0)
    max_pages: int = Field(default=8, gt=0)
    request_timeout_seconds: float = Field(default=20.0, gt=0, allow_inf_nan=False)
    max_response_bytes: int = Field(default=2_000_000, gt=0)
    output_dir: Path = PROJECT_DIR / "outputs"
