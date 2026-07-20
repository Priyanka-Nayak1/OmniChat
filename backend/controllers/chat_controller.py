from fastapi import APIRouter, Depends

from middleware.auth import get_current_user
from models.message import ChatRequest, ChatResponse, MessagesListResponse
from services.chat_service import ChatService

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/{session_id}/messages", response_model=MessagesListResponse)
async def get_messages(session_id: str, current_user: dict = Depends(get_current_user)):
    return await ChatService.get_messages(session_id, current_user["id"])


@router.post("/{session_id}/ask", response_model=ChatResponse)
async def ask(
    session_id: str,
    data: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    return await ChatService.ask(session_id, current_user["id"], data)
