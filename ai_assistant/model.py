"""
对话记录表模型
使用 SQLAlchemy 定义数据库模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Conversation(Base):
    """
    对话记录表
    """
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(String(64), nullable=False, index=True)  # 会话唯一标识
    user_id = Column(String(64), nullable=False, index=True)          # 用户ID
    role = Column(String(16), nullable=False)                         # 角色: user / assistant
    content = Column(Text, nullable=False)                            # 消息内容
    created_at = Column(DateTime, default=datetime.utcnow)            # 创建时间
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, conversation_id={self.conversation_id}, role={self.role})>"


class ConversationSummary(Base):
    """
    对话摘要表（用于长对话总结）
    """
    __tablename__ = "conversation_summaries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(String(64), nullable=False, unique=True, index=True)
    summary = Column(Text)                                            # 对话摘要
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<ConversationSummary(conversation_id={self.conversation_id})>"