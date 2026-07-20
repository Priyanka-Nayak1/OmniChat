from datetime import datetime, timezone
from typing import Any, Literal

from bson import ObjectId

from db.client import get_database


class MessageRepository:
    @staticmethod
    def _collection():
        return get_database().messages

    @staticmethod
    def _serialize(doc: dict[str, Any]) -> dict[str, Any]:
        image = doc.get("image_base64")
        if image and not image.startswith("data:"):
            image = f"data:image/jpeg;base64,{image}"
        return {
            "id": str(doc["_id"]),
            "conversation_id": str(doc["conversation_id"]),
            "user_id": str(doc["user_id"]),
            "role": doc["role"],
            "content": doc["content"],
            "image": image,
            "created_at": doc["created_at"],
        }

    @staticmethod
    async def create(
        conversation_id: str,
        user_id: str,
        role: Literal["user", "assistant"],
        content: str,
        image_base64: str | None = None,
    ) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {
            "conversation_id": ObjectId(conversation_id),
            "user_id": ObjectId(user_id),
            "role": role,
            "content": content,
            "image_base64": image_base64,
            "created_at": now,
        }
        result = await MessageRepository._collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return MessageRepository._serialize(doc)

    @staticmethod
    async def list_by_conversation(conversation_id: str, user_id: str) -> list[dict[str, Any]]:
        cursor = (
            MessageRepository._collection()
            .find(
                {
                    "conversation_id": ObjectId(conversation_id),
                    "user_id": ObjectId(user_id),
                }
            )
            .sort("created_at", 1)
        )
        docs = await cursor.to_list(length=500)
        return [MessageRepository._serialize(doc) for doc in docs]
