"""
Pydantic Schema - Request/Response 定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class ChatRequest(BaseModel):
    """
    聊天请求 Schema
    """
    message: str = Field(..., description="用户输入的消息内容")
    conversation_id: Optional[str] = Field(None, description="会话ID，不传则新建会话")
    user_id: str = Field(..., description="用户ID")


class ChatResponse(BaseModel):
    """
    聊天响应 Schema
    """
    message: str = Field(..., description="助手回复内容")
    conversation_id: str = Field(..., description="会话ID")
    total_tokens: Optional[int] = Field(None, description="消耗的token数量")


class Message(BaseModel):
    """
    单条消息 Schema
    """
    role: str = Field(..., description="角色: user / assistant")
    content: str = Field(..., description="消息内容")
    timestamp: Optional[str] = Field(None, description="时间戳")


class ConversationHistoryResponse(BaseModel):
    """
    会话历史响应 Schema
    """
    conversation_id: str = Field(..., description="会话ID")
    messages: List[Message] = Field(..., description="消息列表")