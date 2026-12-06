from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "yan-ai-agent-python"
    api_prefix: str = "/api"
    app_host: str = "127.0.0.1"
    app_port: int = 8124
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_base_url: str | None = None
    openai_reasoning_effort: str = "medium"
    openai_reasoning_summary: str = "auto"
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
