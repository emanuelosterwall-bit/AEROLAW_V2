import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.schemas.chat import (
    ConversationCreate,
    ConversationResponse,
    ConversationListResponse,
    MessageCreate,
    MessageResponse,
)
from app.services.chat_service import chat_service
from app.rag.chain import qa_chain

router = APIRouter()


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    body: ConversationCreate,
    db: AsyncSession = Depends(get_db),
):
    convo = await chat_service.create_conversation(body.title, db)
    return convo


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(db: AsyncSession = Depends(get_db)):
    convos, total = await chat_service.list_conversations(db)
    return ConversationListResponse(conversations=convos, total=total)


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    convo = await chat_service.get_conversation(conversation_id, db)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return convo


@router.post("/conversations/{conversation_id}/messages", response_model=MessageResponse)
async def send_message(
    conversation_id: uuid.UUID,
    body: MessageCreate,
    db: AsyncSession = Depends(get_db),
):
    convo = await chat_service.get_conversation(conversation_id, db)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Save user message
    await chat_service.add_message(conversation_id, "user", body.content, None, db)

    # Get AI response
    history = [{"role": m.role, "content": m.content} for m in convo.messages]
    result = await qa_chain.answer(body.content, history)

    # Save assistant message
    assistant_msg = await chat_service.add_message(
        conversation_id,
        "assistant",
        result["answer"],
        result.get("sources"),
        db,
    )
    return assistant_msg
