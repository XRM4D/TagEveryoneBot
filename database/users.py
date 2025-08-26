from __future__ import annotations

from sqlalchemy import Column, Integer, BIGINT, VARCHAR, JSON, select
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm.attributes import flag_modified

from database import Base, AsyncSession

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BIGINT, nullable=False, primary_key=True)
    username = Column(VARCHAR(255), nullable=True)
    assigned_chats = Column(MutableDict.as_mutable(JSON), nullable=False, default={"chats": []})

    async def add_chat(self, chat_id: int) -> None:
        async with AsyncSession() as session:
            stmt = select(User).where(User.telegram_id == self.telegram_id)
            res = await session.execute(stmt)
            user = res.scalars().one_or_none()
            if user is None:
                raise ValueError(f"No user found with telegram_id {self.telegram_id}")

            if user.assigned_chats is None or "chats" not in user.assigned_chats:
                user.assigned_chats = {"chats": []}

            if chat_id not in user.assigned_chats["chats"]:
                user.assigned_chats["chats"].append(chat_id)

                flag_modified(user, "assigned_chats")

                await session.commit()

    @staticmethod
    async def add(user: User) -> None:
        async with AsyncSession() as session:
            session.add(user)
            await session.commit()

    @staticmethod
    async def get_by_telegram_id(telegram_id: int) -> User | None:
        async with AsyncSession() as session:
            stmt = select(User).where(User.telegram_id == telegram_id)
            res = await session.execute(stmt)
            return res.scalars().one_or_none()

    @staticmethod
    async def delete_by_telegram_id(telegram_id: int) -> None:
        async with AsyncSession() as session:
            stmt = select(User).where(User.telegram_id == telegram_id)
            res = await session.execute(stmt)
            user = res.scalars().one_or_none()
            if user:
                await session.delete(user)
                await session.commit()