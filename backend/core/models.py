from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Literal
from datetime import datetime

class ChatMessage(BaseModel):
    """Single chat message"""
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    """Incoming chat request"""
    message: str
    conversation_id: Optional[str] = None
    mode: Literal["chat", "analysis", "trivia"] = "chat"

class ChatResponse(BaseModel):
    """Chat response with metadata"""
    model_config = ConfigDict(protected_namespaces=())
    
    response: str
    conversation_id: str
    sources: Optional[List[str]] = None
    model_used: str
    tokens_used: Optional[int] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    environment: str
    llm_available: bool
    database_connected: bool