from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from scalar_fastapi import add_scalar_reference

from yan_ai_agent_python.api.routes.health import router as health_router
from yan_ai_agent_python.api.routes.responses import router as responses_router
from yan_ai_agent_python.config import get_settings
from yan_ai_agent_python.database import create_database_engine, create_session_factory
from yan_ai_agent_python.llm.client import LLMClient
from yan_ai_agent_python.services.chat import ChatService

settings = get_settings()


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    database_engine = create_database_engine(settings)
    application.state.database_engine = database_engine
    application.state.session_factory = create_session_factory(database_engine)
    llm_client = LLMClient(settings)
    application.state.chat_service = ChatService(llm_client)
    try:
        yield
    finally:
        await database_engine.dispose()
        await llm_client.close()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)
app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(responses_router, prefix=settings.api_prefix)
add_scalar_reference(app, route="/docs")


def run() -> None:
    uvicorn.run(app, host=settings.app_host, port=settings.app_port)


if __name__ == "__main__":
    run()
