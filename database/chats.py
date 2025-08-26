from __future__ import annotations
from sqlalchemy import Column, Integer, BIGINT, JSON, select
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm.attributes import flag_modified

from database import Base, AsyncSession

import logging

logger = logging.getLogger(__name__)

class Chat(Base):
    __tablename__ = 'chats'
    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BIGINT, primary_key=True)
    members = Column(MutableDict.as_mutable(JSON), nullable=False, default={"members": []})

    async def get_members(self) -> list[int]:
        return self.members.get("members", [])

    async def add_member(self, member_id: int) -> None:
        async with AsyncSession() as session:
            stmt = select(Chat).where(Chat.telegram_id == self.telegram_id)
            res = await session.execute(stmt)
            chat = res.scalars().one_or_none()
            if chat is None:
                return

            logger.info("Adding member %s to chat %s", member_id, self.telegram_id)

            if "members" not in chat.members:
                chat.members["members"] = []

            if member_id not in chat.members["members"]:
                chat.members["members"].append(member_id)
                logger.info(chat.members)

                flag_modified(chat, "members")

                await session.commit()

    @staticmethod
    async def delete(chat_id: int) -> None:
        async with AsyncSession() as session:
            stmt = select(Chat).where(Chat.telegram_id == chat_id)
            res = await session.execute(stmt)
            chat = res.scalars().one_or_none()
            if chat:
                await session.delete(chat)
                await session.commit()

    @staticmethod
    async def add(chat: Chat) -> None:
        async with AsyncSession() as session:
            session.add(chat)
            await session.commit()

    @staticmethod
    async def get(chat_id: int) -> Chat | None:
        async with AsyncSession() as session:
            stmt = select(Chat).where(Chat.telegram_id == chat_id)
            res = await session.execute(stmt)
            return res.scalars().one_or_none()
