"""
LangChain Chain 定义 - 支持 Agent 和普通对话
"""

from langchain_classic.agents import AgentExecutor
from langchain_classic.agents.openai_tools.base import create_openai_tools_agent
from langchain_classic.chains import LLMChain
from langchain_classic.chains.conversation.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI

from .prompts import base_prompt, summary_prompt, tool_prompt


def create_base_chain(llm: ChatOpenAI) -> LLMChain:
    """
    创建基础对话链
    """
    return LLMChain(
        llm=llm,
        prompt=base_prompt,
        memory=ConversationBufferMemory(memory_key="history", return_messages=True),
        verbose=True,
    )


def create_agent_chain(llm: ChatOpenAI, tools: list | None = None) -> AgentExecutor:
    """
    创建带工具调用的 Agent 链
    使用 LangChain v1.x 的新 API
    """
    tool_names = "\n".join(
        [f"- {tool.name}: {tool.description}" for tool in (tools or [])]
    )
    prompt = tool_prompt.partial(tool_names=tool_names)

    agent = create_openai_tools_agent(llm=llm, tools=tools or [], prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools or [],
        memory=ConversationBufferMemory(memory_key="history", return_messages=True),
        verbose=True,
        handle_parsing_errors=True,
    )


def create_summary_chain(llm: ChatOpenAI) -> LLMChain:
    """
    创建对话总结链
    """
    return LLMChain(llm=llm, prompt=summary_prompt, verbose=True)
