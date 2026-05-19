"""
LangChain 依赖注入 - 提供 LLM 实例、Memory、数据库连接等依赖
"""

from typing import Generator

from langchain_classic.chains.conversation.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_openai import ChatOpenAI
from pydantic import SecretStr
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class Settings(BaseSettings):
    """配置类 - 从 .env 文件读取配置"""

    # LLM 配置
    glm_api_key: str
    glm_model: str = "glm-4-flash"
    glm_base_url: str = "https://open.bigmodel.cn/api/paas/v4/"

    # Redis 配置（用于分布式会话存储）
    redis_url: str = "redis://localhost:6379/0"

    # 数据库配置
    database_url: str = "sqlite:///./test.db"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore",
    }


settings = Settings()

# 创建数据库引擎和会话工厂
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """数据库依赖 - 获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_llm() -> ChatOpenAI:
    """LLM 依赖 - 获取 LLM 实例"""
    return ChatOpenAI(
        api_key=SecretStr(settings.glm_api_key),
        base_url=settings.glm_base_url,
        model=settings.glm_model,
        temperature=0.1,
        verbose=True,
    )


def get_memory(conversation_id: str) -> ConversationBufferMemory:
    """Memory 依赖 - 获取会话记忆（使用 Redis）"""
    chat_history = RedisChatMessageHistory(
        session_id=conversation_id, url=settings.redis_url
    )

    return ConversationBufferMemory(
        chat_memory=chat_history, memory_key="history", return_messages=True
    )
