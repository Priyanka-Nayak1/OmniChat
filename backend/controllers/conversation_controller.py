from fastapi import APIRouter, Depends

from middleware.auth import get_current_user
from models.conversation import ConversationListResponse, ConversationResponse
from services.conversation_service import ConversationService

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("", response_model=ConversationListResponse)
async def list_conversations(current_user: dict = Depends(get_current_user)):
    return await ConversationService.list_for_user(current_user["id"])


@router.get("/{session_id}", response_model=ConversationResponse)
async def get_conversation(session_id: str, current_user: dict = Depends(get_current_user)):
    return await ConversationService.get_for_user(session_id, current_user["id"])
