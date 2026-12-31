from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import AIConversation, AIMessage, User
from app.schemas.learning import AIChatRequest, AIConversationOut
from ml.doubt_assistant import get_ai_response

router = APIRouter(prefix="/assistant", tags=["AI Doubt Assistant"])
settings = get_settings()


@router.get("/conversations", response_model=List[AIConversationOut])
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(AIConversation)
        .filter(AIConversation.student_id == current_user.id)
        .order_by(AIConversation.updated_at.desc())
        .all()
    )


@router.post("/chat", response_model=AIConversationOut)
async def chat_with_assistant(
    payload: AIChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = None
    if payload.conversation_id:
        conversation = (
            db.query(AIConversation)
            .filter(AIConversation.id == payload.conversation_id, AIConversation.student_id == current_user.id)
            .first()
        )

    if not conversation:
        title = payload.message[:60] + ("..." if len(payload.message) > 60 else "")
        conversation = AIConversation(
            student_id=current_user.id,
            title=title,
            topic=payload.topic,
        )
        db.add(conversation)
        db.flush()

    history = [{"role": m.role, "content": m.content} for m in conversation.messages]

    user_msg = AIMessage(
        conversation_id=conversation.id,
        role="user",
        content=payload.message,
        provider="user",
    )
    db.add(user_msg)

    reply_text, provider_used = await get_ai_response(
        user_message=payload.message,
        topic=payload.topic,
        history=history,
        ai_provider=settings.AI_PROVIDER,
        openai_api_key=settings.OPENAI_API_KEY,
        openai_model=settings.OPENAI_MODEL,
        gemini_api_key=settings.GEMINI_API_KEY,
        gemini_model=settings.GEMINI_MODEL,
    )

    ai_msg = AIMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=reply_text,
        provider=provider_used,
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(conversation)
    return conversation
