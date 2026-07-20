from fastapi import HTTPException, status

from models.message import ChatRequest, ChatResponse, MessageResponse, MessagesListResponse
from repositories.conversation_repository import ConversationRepository
from repositories.message_repository import MessageRepository
from services.rag_service import RagService


class ChatService:
    @staticmethod
    def to_message_response(msg: dict) -> MessageResponse:
        return MessageResponse(
            id=msg["id"],
            role=msg["role"],
            content=msg["content"],
            image=msg.get("image"),
            created_at=msg["created_at"],
        )

    @staticmethod
    async def get_messages(session_id: str, user_id: str) -> MessagesListResponse:
        conv = await ConversationRepository.find_by_id_and_user(session_id, user_id)
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

        messages = await MessageRepository.list_by_conversation(session_id, user_id)
        return MessagesListResponse(messages=[ChatService.to_message_response(m) for m in messages])

    @staticmethod
    async def ask(session_id: str, user_id: str, data: ChatRequest) -> ChatResponse:
        conv = await ConversationRepository.find_by_id_and_user(session_id, user_id)
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
        if conv["upload_status"] != "ready":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Upload is not ready. Please upload a document first.",
            )

        query = data.query.strip()
        image_payload = data.image
        if not query and not image_payload:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query or image is required")

        user_msg = await MessageRepository.create(
            conversation_id=session_id,
            user_id=user_id,
            role="user",
            content=query or "Describe this image.",
            image_base64=image_payload,
        )

        answer = RagService.ask(user_id, session_id, query or "Describe this image.", image_payload)
        assistant_msg = await MessageRepository.create(
            conversation_id=session_id,
            user_id=user_id,
            role="assistant",
            content=answer,
        )
        await ConversationRepository.touch(session_id, user_id)

        return ChatResponse(
            answer=answer,
            user_message_id=user_msg["id"],
            assistant_message_id=assistant_msg["id"],
        )
