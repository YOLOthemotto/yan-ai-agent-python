from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def resolve_env_file(project_root: Path = PROJECT_ROOT) -> Path:
    current_directory_env = Path.cwd() / ".env"
    if current_directory_env.is_file():
        return current_directory_env

    project_env = project_root / ".env"
    if project_env.is_file():
        return project_env

    return current_directory_env


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=resolve_env_file(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "yan-ai-agent-python"
    api_prefix: str = "/api"
    app_host: str = "127.0.0.1"
    app_port: int = 8124
    llm_provider: Literal["openai_compatible"] = "openai_compatible"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_base_url: str | None = None
    openai_reasoning_effort: str = "medium"
    openai_reasoning_summary: str = "auto"
    openai_timeout_seconds: float = Field(default=60.0, gt=0)
    embedding_api_key: SecretStr | None = None
    embedding_base_url: str | None = None
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    database_url: SecretStr = SecretStr("postgresql://yanai:yanai123@localhost:5432/yan_ai_agent")
    database_pool_size: int = 5
    database_pool_max_overflow: int = 5
    database_pool_timeout: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings()
