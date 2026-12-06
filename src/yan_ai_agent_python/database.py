from sqlalchemy import make_url, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from yan_ai_agent_python.config import Settings


class Base(DeclarativeBase):
    pass


def get_async_database_url(settings: Settings) -> str:
    database_url = make_url(settings.database_url.get_secret_value())
    if database_url.get_backend_name() != "postgresql":
        raise ValueError("DATABASE_URL must use PostgreSQL")

    return database_url.set(drivername="postgresql+psycopg").render_as_string(hide_password=False)


def create_database_engine(settings: Settings) -> AsyncEngine:
    return create_async_engine(
        get_async_database_url(settings),
        pool_pre_ping=True,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_pool_max_overflow,
        pool_timeout=settings.database_pool_timeout,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def check_database_connection(session: AsyncSession) -> None:
    result = await session.scalar(text("SELECT 1"))
    if result != 1:
        raise RuntimeError("Database health query returned an unexpected result")
