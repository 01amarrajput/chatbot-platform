from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime
from enum import Enum

class ChannelEnum(str, Enum):
    web    = "web"
    mobile = "mobile"
    api    = "api"

class RoleEnum(str, Enum):
    user  = "user"
    agent = "agent"
    admin = "admin"

class EntityModel(BaseModel):
    entity:     str
    value:      str
    start:      int = 0
    end:        int = 0
    confidence: float = 1.0

class MessageModel(BaseModel):
    text:       str
    sender:     str
    intent:     Optional[str] = None
    confidence: Optional[float] = None
    entities:   List[EntityModel] = []
    timestamp:  datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    message:        str
    conversationId: str
    userId:         Optional[str] = None
    channel:        ChannelEnum = ChannelEnum.web

class ChatResponse(BaseModel):
    text:         str
    intent:       str
    confidence:   float
    entities:     List[EntityModel] = []
    responseTime: int
    escalated:    bool = False

class IntentCreate(BaseModel):
    name:            str
    trainingPhrases: List[str]
    responses:       List[str]
    priority:        int = 1

class IntentUpdate(BaseModel):
    trainingPhrases: Optional[List[str]] = None
    responses:       Optional[List[str]] = None
    priority:        Optional[int] = None
    active:          Optional[bool] = None

class LoginRequest(BaseModel):
    email:    str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    role:         str
