from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    AsyncEngine,
    async_sessionmaker,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from .settings import settings

engine: AsyncEngine = create_async_engine(
    settings.db_url, echo=False, poolclass=NullPool
)

async_session_maker: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine, expire_on_commit=False, class_=AsyncSession
)


class AlchemyBaseModel(DeclarativeBase):
    """
    Базовый класс всех моделей sql-алхимии.
    """

    class Config:
        orm_mode = True
