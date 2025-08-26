import asyncio

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker  # асинхронные аналоги
from sqlalchemy.orm import DeclarativeBase

from settings.config import POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB

async_sql_uri = (
    f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@postgres/{POSTGRES_DB}"
)

async_engine = create_async_engine(async_sql_uri, future=True)

AsyncSession = async_sessionmaker(
    async_engine,
    expire_on_commit=False
)

class Base(DeclarativeBase):
    pass

def init_db():
    from database.users import User
    from database.chats import Chat

    async def _create_all():
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:  
        asyncio.run(_create_all())
    else:
        if loop.is_running():
            loop.create_task(_create_all())
        else:
            asyncio.run(_create_all())
