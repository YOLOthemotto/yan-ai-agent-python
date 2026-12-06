from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from yan_ai_agent_python.config import Settings


def create_chat_model(settings: Settings) -> ChatOpenAI:
    if settings.openai_api_key is None:
        raise RuntimeError("OPENAI_API_KEY is required to create the chat model")

    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        use_responses_api=True,
        reasoning={
            "effort": settings.openai_reasoning_effort,
            "summary": settings.openai_reasoning_summary,
        },
    )


def create_embedding_model(settings: Settings) -> OpenAIEmbeddings:
    if settings.embedding_api_key is None:
        raise RuntimeError("EMBEDDING_API_KEY is required to create the embedding model")

    return OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.embedding_api_key,
        base_url=settings.embedding_base_url,
        dimensions=settings.embedding_dimensions,
    )
