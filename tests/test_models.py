from pydantic import SecretStr

from yan_ai_agent_python.config import Settings
from yan_ai_agent_python.models import create_chat_model, create_embedding_model


def test_chat_and_embedding_models_use_independent_credentials() -> None:
    settings = Settings(
        _env_file=None,
        openai_api_key=SecretStr("chat-key"),
        openai_base_url="https://chat.example/v1",
        embedding_api_key=SecretStr("embedding-key"),
        embedding_base_url="https://embedding.example/v1",
    )

    chat_model = create_chat_model(settings)
    embedding_model = create_embedding_model(settings)

    assert chat_model.openai_api_base == "https://chat.example/v1"
    assert chat_model.model_name == settings.openai_model
    assert chat_model.use_responses_api is True
    assert chat_model.reasoning == {"effort": "medium", "summary": "auto"}
    assert embedding_model.openai_api_base == "https://embedding.example/v1"
    assert embedding_model.model == settings.embedding_model
    assert embedding_model.dimensions == settings.embedding_dimensions
