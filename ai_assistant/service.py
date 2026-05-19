"""
业务逻辑层 - AI Agent 服务
调用 Chain + 工具 + 数据聚合
"""

import uuid
from datetime import datetime
from typing import List, Optional

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from sqlalchemy.orm import Session

from .chains import create_agent_chain, create_base_chain, create_summary_chain
from .model import Conversation, ConversationSummary
from .schema import ChatResponse, Message


class AIAssistantService:
    """
    AI 助手服务类 - 支持普通对话和工具调用
    """

    def __init__(self, llm, db: Session):
        self.llm = llm
        self.db = db
        self.base_chain = create_base_chain(llm)
        self.summary_chain = create_summary_chain(llm)

    def generate_conversation_id(self) -> str:
        """生成新的会话ID"""
        return str(uuid.uuid4())

    def save_message(self, conversation_id: str, user_id: str, role: str, content: str):
        """保存消息到数据库"""
        message = Conversation(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            created_at=datetime.utcnow(),
        )
        self.db.add(message)
        self.db.commit()

    def get_conversation_history(self, conversation_id: str) -> List[Message]:
        """获取会话历史"""
        messages = (
            self.db.query(Conversation)
            .filter(Conversation.conversation_id == conversation_id)
            .order_by(Conversation.created_at)
            .all()
        )

        return [
            Message(
                role=msg.role, content=msg.content, timestamp=msg.created_at.isoformat()
            )
            for msg in messages
        ]

    def build_history_from_db(self, conversation_id: str) -> List[BaseMessage]:
        """从数据库构建 LangChain 格式的历史消息"""
        history = self.get_conversation_history(conversation_id)
        langchain_messages = []

        for msg in history:
            if msg.role == "user":
                langchain_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                langchain_messages.append(AIMessage(content=msg.content))

        return langchain_messages

    def chat(
        self, message: str, user_id: str, conversation_id: Optional[str] = None
    ) -> ChatResponse:
        """核心聊天方法 - 基础对话"""
        if not conversation_id:
            conversation_id = self.generate_conversation_id()

        self.save_message(conversation_id, user_id, "user", message)

        history = self.build_history_from_db(conversation_id)
        self.base_chain.memory.chat_memory.add_messages(history)

        response = self.base_chain.run(
            input=message, user_id=user_id, conversation_id=conversation_id
        )

        self.save_message(conversation_id, user_id, "assistant", response)

        return ChatResponse(message=response, conversation_id=conversation_id)

    def chat_with_tools(
        self,
        message: str,
        user_id: str,
        conversation_id: Optional[str] = None,
        tools: list | None = None,
    ) -> ChatResponse:
        """带工具调用的聊天方法"""
        if not conversation_id:
            conversation_id = self.generate_conversation_id()

        self.save_message(conversation_id, user_id, "user", message)

        agent_executor = create_agent_chain(self.llm, tools or [])

        history = self.build_history_from_db(conversation_id)
        agent_executor.memory.chat_memory.add_messages(history)

        response = agent_executor.invoke(
            {"input": message, "user_id": user_id, "conversation_id": conversation_id}
        )

        answer = response.get("output", "")
        self.save_message(conversation_id, user_id, "assistant", answer)

        return ChatResponse(message=answer, conversation_id=conversation_id)

    def summarize_conversation(self, conversation_id: str) -> str:
        """总结会话"""
        history = self.get_conversation_history(conversation_id)
        conversation_text = "\n".join([f"{msg.role}: {msg.content}" for msg in history])

        summary = self.summary_chain.run(conversation_history=conversation_text)

        existing_summary = (
            self.db.query(ConversationSummary)
            .filter(ConversationSummary.conversation_id == conversation_id)
            .first()
        )

        if existing_summary:
            existing_summary.summary = summary
        else:
            new_summary = ConversationSummary(
                conversation_id=conversation_id, summary=summary
            )
            self.db.add(new_summary)

        self.db.commit()
        return summary

    def delete_conversation(self, conversation_id: str) -> bool:
        """删除会话"""
        try:
            self.db.query(Conversation).filter(
                Conversation.conversation_id == conversation_id
            ).delete()
            self.db.query(ConversationSummary).filter(
                ConversationSummary.conversation_id == conversation_id
            ).delete()
            self.db.commit()
            return True
        except Exception:
            self.db.rollback()
            return False
