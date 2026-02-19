import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.conversation import Conversation, Message


class ChatService:
    async def create_conversation(self, title: str | None, db: AsyncSession) -> Conversation:
        convo = Conversation(title=title or "New Conversation")
        db.add(convo)
        await db.commit()
        # Re-fetch with eager-loaded messages to avoid lazy-load outside async context
        return await self.get_conversation(convo.id, db)

    async def get_conversation(self, convo_id: uuid.UUID, db: AsyncSession) -> Conversation | None:
        result = await db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == convo_id)
        )
        return result.scalar_one_or_none()

    async def list_conversations(self, db: AsyncSession) -> tuple[list[Conversation], int]:
        result = await db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .order_by(Conversation.updated_at.desc())
        )
        convos = list(result.scalars().all())
        count_result = await db.execute(select(func.count(Conversation.id)))
        total = count_result.scalar()
        return convos, total

    async def add_message(
        self,
        convo_id: uuid.UUID,
        role: str,
        content: str,
        sources: dict | None,
        db: AsyncSession,
    ) -> Message:
        msg = Message(
            conversation_id=convo_id,
            role=role,
            content=content,
            sources=sources,
        )
        db.add(msg)
        await db.commit()
        await db.refresh(msg)
        return msg


chat_service = ChatService()
