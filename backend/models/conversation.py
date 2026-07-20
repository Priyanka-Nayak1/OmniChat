from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ConversationResponse(BaseModel):
    id: str
    title: str
    file_type: Literal["pdf", "image", "audio", "video"]
    filename: str
    upload_status: Literal["processing", "ready", "failed"]
    created_at: datetime
    updated_at: datetime
    video_summary: str | None = None
    video_timestamps: list[dict] | None = None
    video_diarization: list[dict] | None = None
    file_url: str | None = None


class ConversationListResponse(BaseModel):
    conversations: list[ConversationResponse]
