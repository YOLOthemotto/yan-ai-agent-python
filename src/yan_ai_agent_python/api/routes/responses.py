from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status

from yan_ai_agent_python.api.schemas.chat import ResponseRequest, ResponseResult
from yan_ai_agent_python.llm.client import (
    LLMAuthenticationError,
    LLMConfigurationError,
    LLMProviderError,
    LLMTimeoutError,
)
from yan_ai_agent_python.services.chat import ChatService

router = APIRouter(prefix="/v1", tags=["responses"])


def get_chat_service(request: Request) -> ChatService:
    return request.app.state.chat_service


@router.post(
    "/responses",
    response_model=ResponseResult,
    summary="Create a model response",
)
async def create_response(
    request: ResponseRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> ResponseResult:
    request_id = f"req_{uuid4().hex}"

    try:
        message = await service.respond(request_id, request.messages)
    except LLMConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The model service is not configured",
        ) from exc
    except LLMTimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="The model request timed out",
        ) from exc
    except LLMAuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The model provider rejected the configured credentials",
        ) from exc
    except LLMProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The model provider could not complete the request",
        ) from exc

    return ResponseResult(request_id=request_id, message=message)
