from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from pydantic import SecretStr

from yan_ai_agent_python.api.schemas.chat import ChatMessage
from yan_ai_agent_python.config import Settings
from yan_ai_agent_python.llm.client import LLMClient, LLMConfigurationError
from yan_ai_agent_python.services.chat import ChatService


@pytest.mark.asyncio
async def test_llm_client_uses_responses_api() -> None:
    settings = Settings(
        _env_file=None,
        openai_api_key=SecretStr("test-key"),
        openai_model="test-model",
        openai_base_url="https://provider.example/v1",
        openai_reasoning_effort="low",
        openai_reasoning_summary="detailed",
        openai_timeout_seconds=12.5,
    )
    sdk_client = Mock()
    sdk_client.responses.create = AsyncMock(
        return_value=SimpleNamespace(output_text="RAG combines retrieval and generation.")
    )
    llm_client = LLMClient(settings, sdk_client=sdk_client)
    messages = [ChatMessage(role="user", content="What is RAG?")]

    content = await llm_client.create_response(messages)

    assert content == "RAG combines retrieval and generation."
    sdk_client.responses.create.assert_awaited_once_with(
        model="test-model",
        input=[{"role": "user", "content": "What is RAG?"}],
        reasoning={"effort": "low", "summary": "detailed"},
        timeout=12.5,
    )


@pytest.mark.asyncio
async def test_llm_client_reports_missing_api_key() -> None:
    llm_client = LLMClient(Settings(_env_file=None))

    with pytest.raises(LLMConfigurationError, match="OPENAI_API_KEY"):
        await llm_client.create_response([ChatMessage(role="user", content="Hello")])


@pytest.mark.asyncio
async def test_chat_service_adds_learning_coach_system_prompt() -> None:
    llm_client = Mock()
    llm_client.create_response = AsyncMock(return_value="A practical explanation.")
    service = ChatService(llm_client)

    result = await service.respond(
        "req_test",
        [ChatMessage(role="user", content="Explain connection pools.")],
    )

    messages = llm_client.create_response.await_args.args[0]
    assert messages[0].role == "system"
    assert "Yan AI Learning Coach" in messages[0].content
    assert messages[1].role == "user"
    assert result == ChatMessage(role="assistant", content="A practical explanation.")
