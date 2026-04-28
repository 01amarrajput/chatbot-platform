"""
models/conversation.py — Pydantic models for conversations and messages.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class SenderEnum(str, Enum):
    user  = "user"
    bot   = "bot"
    agent = "agent"


class StatusEnum(str, Enum):
    active    = "active"
    escalated = "escalated"
    resolved  = "resolved"


class ChannelEnum(str, Enum):
    web    = "web"
    mobile = "mobile"
    api    = "api"


class EntityModel(BaseModel):
    entity:     str
    value:      str
    start:      int = 0
    end:        int = 0
    confidence: float = 1.0


class MessageModel(BaseModel):
    text:       str
    sender:     SenderEnum
    intent:     Optional[str]     = None
    confidence: Optional[float]   = None
    entities:   List[EntityModel] = []
    timestamp:  datetime          = Field(default_factory=datetime.utcnow)


class ConversationCreate(BaseModel):
    userId:  Optional[str] = None
    channel: ChannelEnum   = ChannelEnum.web


class ConversationResponse(BaseModel):
    id:          str
    userId:      Optional[str]
    channel:     str
    status:      str
    messages:    List[MessageModel] = []
    startTime:   datetime
    endTime:     Optional[datetime] = None
    escalatedAt: Optional[datetime] = None


class ChatRequest(BaseModel):
    message:        str
    conversationId: str
    userId:         Optional[str] = None
    channel:        ChannelEnum   = ChannelEnum.web


class ChatResponse(BaseModel):
    text:         str
    intent:       str
    confidence:   float
    entities:     List[EntityModel] = []
    responseTime: int
    escalated:    bool = False
