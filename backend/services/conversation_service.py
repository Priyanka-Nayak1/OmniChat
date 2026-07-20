from fastapi import HTTPException, status

from models.conversation import ConversationListResponse, ConversationResponse
from repositories.conversation_repository import ConversationRepository


class ConversationService:
    @staticmethod
    def to_response(conv: dict) -> ConversationResponse:
        return ConversationResponse(
            id=conv["id"],
            title=conv["title"],
            file_type=conv["file_type"],
            filename=conv["filename"],
            upload_status=conv["upload_status"],
            created_at=conv["created_at"],
            updated_at=conv["updated_at"],
        )

    @staticmethod
    async def list_for_user(user_id: str) -> ConversationListResponse:
        conversations = await ConversationRepository.list_by_user(user_id)
        return ConversationListResponse(
            conversations=[ConversationService.to_response(c) for c in conversations]
        )

    @staticmethod
    async def get_for_user(session_id: str, user_id: str) -> ConversationResponse:
        conv = await ConversationRepository.find_by_id_and_user(session_id, user_id)
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
        return ConversationService.to_response(conv)
