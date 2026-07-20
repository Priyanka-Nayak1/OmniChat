from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from db.client import get_database


class UserRepository:
    @staticmethod
    def _collection():
        return get_database().users

    @staticmethod
    def _serialize(doc: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": str(doc["_id"]),
            "name": doc["name"],
            "email": doc["email"],
            "password_hash": doc["password_hash"],
            "created_at": doc.get("created_at"),
        }

    @staticmethod
    async def find_by_email(email: str) -> dict[str, Any] | None:
        doc = await UserRepository._collection().find_one({"email": email.lower()})
        return UserRepository._serialize(doc) if doc else None

    @staticmethod
    async def find_by_id(user_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(user_id):
            return None
        doc = await UserRepository._collection().find_one({"_id": ObjectId(user_id)})
        return UserRepository._serialize(doc) if doc else None

    @staticmethod
    async def create(name: str, email: str, password_hash: str) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {
            "name": name,
            "email": email.lower(),
            "password_hash": password_hash,
            "created_at": now,
        }
        result = await UserRepository._collection().insert_one(doc)
        doc["_id"] = result.inserted_id
        return UserRepository._serialize(doc)
