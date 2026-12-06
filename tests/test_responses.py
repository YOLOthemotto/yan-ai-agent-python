from unittest.mock import AsyncMock, Mock

from fastapi.testclient import TestClient

from yan_ai_agent_python.api.routes.responses import get_chat_service
from yan_ai_agent_python.api.schemas.chat import ChatMessage
from yan_ai_agent_python.llm.client import (
    LLMAuthenticationError,
    LLMConfigurationError,
    LLMProviderError,
    LLMTimeoutError,
)
from yan_ai_agent_python.main import app


def test_create_response_returns_request_id_and_assistant_message() -> None:
    service = Mock()
    service.respond = AsyncMock(
        return_value=ChatMessage(role="assistant", content="A concise answer.")
    )
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "user", "content": "Explain RAG."}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["request_id"].startswith("req_")
    assert response.json()["message"] == {
        "role": "assistant",
        "content": "A concise answer.",
    }
    service.respond.assert_awaited_once()
    assert service.respond.await_args.args[1][0].content == "Explain RAG."


def test_create_response_validates_messages() -> None:
    service = Mock()
    service.respond = AsyncMock()
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "system", "content": "Be helpful."}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    service.respond.assert_not_awaited()


def test_create_response_maps_provider_timeout() -> None:
    service = Mock()
    service.respond = AsyncMock(side_effect=LLMTimeoutError("timed out"))
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "user", "content": "Hello"}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 504
    assert response.json() == {"detail": "The model request timed out"}


def test_create_response_maps_missing_configuration() -> None:
    service = Mock()
    service.respond = AsyncMock(side_effect=LLMConfigurationError("missing key"))
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "user", "content": "Hello"}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {"detail": "The model service is not configured"}


def test_create_response_maps_provider_authentication_error() -> None:
    service = Mock()
    service.respond = AsyncMock(side_effect=LLMAuthenticationError("invalid key"))
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "user", "content": "Hello"}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 502
    assert response.json() == {"detail": "The model provider rejected the configured credentials"}


def test_create_response_maps_provider_error() -> None:
    service = Mock()
    service.respond = AsyncMock(side_effect=LLMProviderError("unavailable"))
    app.dependency_overrides[get_chat_service] = lambda: service

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/responses",
                json={"messages": [{"role": "user", "content": "Hello"}]},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 502
    assert response.json() == {"detail": "The model provider could not complete the request"}
