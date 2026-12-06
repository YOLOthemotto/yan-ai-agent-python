from collections.abc import Sequence

from openai import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
)

from yan_ai_agent_python.api.schemas.chat import ChatMessage
from yan_ai_agent_python.config import Settings


class LLMError(Exception):
    """Base exception for model communication failures."""


class LLMConfigurationError(LLMError):
    pass


class LLMTimeoutError(LLMError):
    pass


class LLMAuthenticationError(LLMError):
    pass


class LLMProviderError(LLMError):
    pass


class LLMClient:
    def __init__(self, settings: Settings, sdk_client: AsyncOpenAI | None = None) -> None:
        self._settings = settings
        self._sdk_client = sdk_client
        self._owns_sdk_client = sdk_client is None

    async def create_response(self, messages: Sequence[ChatMessage]) -> str:
        client = self._get_sdk_client()
        input_messages = [
            {"role": message.role, "content": message.content} for message in messages
        ]

        try:
            response = await client.responses.create(
                model=self._settings.openai_model,
                input=input_messages,
                reasoning={
                    "effort": self._settings.openai_reasoning_effort,
                    "summary": self._settings.openai_reasoning_summary,
                },
                timeout=self._settings.openai_timeout_seconds,
            )
        except APITimeoutError as exc:
            raise LLMTimeoutError("The model provider timed out") from exc
        except AuthenticationError as exc:
            raise LLMAuthenticationError("The model provider rejected the API key") from exc
        except (APIConnectionError, APIStatusError, APIError) as exc:
            raise LLMProviderError("The model provider could not complete the request") from exc

        output_text = response.output_text.strip()
        if not output_text:
            raise LLMProviderError("The model provider returned an empty response")
        return output_text

    async def close(self) -> None:
        if self._owns_sdk_client and self._sdk_client is not None:
            await self._sdk_client.close()

    def _get_sdk_client(self) -> AsyncOpenAI:
        if self._sdk_client is not None:
            return self._sdk_client

        if self._settings.openai_api_key is None:
            raise LLMConfigurationError("OPENAI_API_KEY is not configured")

        self._sdk_client = AsyncOpenAI(
            api_key=self._settings.openai_api_key.get_secret_value(),
            base_url=self._settings.openai_base_url,
            max_retries=0,
        )
        return self._sdk_client
