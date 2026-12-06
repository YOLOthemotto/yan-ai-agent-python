from collections.abc import Sequence
from logging import getLogger

from yan_ai_agent_python.api.schemas.chat import ChatMessage
from yan_ai_agent_python.llm.client import LLMClient

logger = getLogger(__name__)

LEARNING_COACH_PROMPT = (
    "You are Yan AI Learning Coach. Explain technical topics for a developer who is learning "
    "Java, Python, databases, and AI application development. Prefer clear reasoning, small "
    "examples, and practical next steps. State uncertainty instead of inventing facts."
)


class ChatService:
    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client

    async def respond(
        self,
        request_id: str,
        messages: Sequence[ChatMessage],
    ) -> ChatMessage:
        logger.info("Creating model response", extra={"request_id": request_id})
        model_messages = list(messages)
        if not any(message.role == "system" for message in model_messages):
            model_messages.insert(
                0,
                ChatMessage(role="system", content=LEARNING_COACH_PROMPT),
            )

        content = await self._llm_client.create_response(model_messages)
        return ChatMessage(role="assistant", content=content)
