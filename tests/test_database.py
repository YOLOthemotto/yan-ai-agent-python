from pydantic import SecretStr

from yan_ai_agent_python.config import Settings
from yan_ai_agent_python.database import get_async_database_url


def test_database_url_uses_psycopg_async_dialect() -> None:
    settings = Settings(
        _env_file=None,
        database_url=SecretStr("postgresql://yanai:yanai123@localhost:5432/yan_ai_agent"),
    )

    database_url = get_async_database_url(settings)

    assert database_url.startswith(
        "postgresql+psycopg://yanai:yanai123@localhost:5432/yan_ai_agent"
    )
