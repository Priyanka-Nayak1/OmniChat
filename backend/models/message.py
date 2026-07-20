from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    query: str
    image: Optional[str] = None


class MessageResponse(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    image: Optional[str] = None
    created_at: datetime


class MessagesListResponse(BaseModel):
    messages: list[MessageResponse]


class ChatResponse(BaseModel):
    answer: str
    user_message_id: str
    assistant_message_id: str
