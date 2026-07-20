from datetime import datetime, timezone
from typing import Any, Literal

from bson import ObjectId

from db.client import get_database


class ConversationRepository:
    @staticmethod
    def _collection():
        return get_database().conversations

    @staticmethod
    def _serialize(doc: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": str(doc["_id"]),
            "user_id": str(doc["user_id"]),
            "title": doc["title"],
            "file_type": doc["file_type"],
            "filename": doc["filename"],
            "upload_status": doc["upload_status"],
            "created_at": doc["created_at"],
            "updated_at": doc["updated_at"],
            "video_summary": doc.get("video_summary"),
            "video_timestamps": doc.get("video_timestamps"),
            "video_diarization": doc.get("video_diarization"),
            "file_url": f"/uploads/{str(doc['user_id'])}/{str(doc['_id'])}/{doc['filename']}" if doc.get("filename") else None,
        }

    @staticmethod
    async def create(
        user_id: str,
        title: str,
        file_type: Literal["pdf", "image", "audio", "video"],
        filename: str,
    ) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": ObjectId(user_id),
            "title": title,
            "file_type": file_type,
            "filename": filename,
            "upload_status": "processing",
            "created_at": now,
            "updated_at": now,
        }
        result = await ConversationRepository._collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return ConversationRepository._serialize(doc)

    @staticmethod
    async def find_by_id_and_user(session_id: str, user_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(session_id):
            return None
        doc = await ConversationRepository._collection().find_one(
            {"_id": ObjectId(session_id), "user_id": ObjectId(user_id)}
        )
        return ConversationRepository._serialize(doc) if doc else None

    @staticmethod
    async def list_by_user(user_id: str) -> list[dict[str, Any]]:
        cursor = (
            ConversationRepository._collection()
            .find({"user_id": ObjectId(user_id)})
            .sort("updated_at", -1)
        )
        docs = await cursor.to_list(length=100)
        return [ConversationRepository._serialize(doc) for doc in docs]

    @staticmethod
    async def set_upload_status(
        session_id: str,
        user_id: str,
        status: Literal["processing", "ready", "failed"],
    ) -> None:
        await ConversationRepository._collection().update_one(
            {"_id": ObjectId(session_id), "user_id": ObjectId(user_id)},
            {
                "$set": {
                    "upload_status": status,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

    @staticmethod
    async def touch(session_id: str, user_id: str) -> None:
        await ConversationRepository._collection().update_one(
            {"_id": ObjectId(session_id), "user_id": ObjectId(user_id)},
            {"$set": {"updated_at": datetime.now(timezone.utc)}},
        )

    @staticmethod
    async def update_video_analysis(
        session_id: str,
        user_id: str,
        summary: str,
        timestamps: list[dict],
        diarization: list[dict],
    ) -> None:
        await ConversationRepository._collection().update_one(
            {"_id": ObjectId(session_id), "user_id": ObjectId(user_id)},
            {
                "$set": {
                    "video_summary": summary,
                    "video_timestamps": timestamps,
                    "video_diarization": diarization,
                    "upload_status": "ready",
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
