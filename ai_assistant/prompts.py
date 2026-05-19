"""
LangChain Prompt 模板定义
"""
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# 基础对话提示模板
base_prompt = ChatPromptTemplate.from_messages([
    ("system", """
你是一个友好的AI助手，擅长帮助用户解决各种问题。

规则：
1. 保持回答友好、专业
2. 如果不知道答案，要诚实地说不知道
3. 回答要简洁明了，避免冗长

用户信息：
- 用户ID: {user_id}
- 会话ID: {conversation_id}
"""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])


# 带工具调用的提示模板
tool_prompt = ChatPromptTemplate.from_messages([
    ("system", """
你是一个强大的AI助手，拥有调用工具的能力。

工具使用规则：
1. 仔细分析用户的问题，判断是否需要调用工具
2. 如果需要调用工具，使用指定的工具格式
3. 如果已经获取了工具结果，基于结果进行总结回答
4. 不要编造工具调用的结果

可用工具：
{tool_names}

用户信息：
- 用户ID: {user_id}
- 会话ID: {conversation_id}
"""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])


# 对话总结提示模板
summary_prompt = ChatPromptTemplate.from_messages([
    ("system", """
请对以下对话进行简洁的总结，保留关键信息。

总结要求：
1. 概括对话的主要内容和问题
2. 记录用户的关键需求
3. 不超过100字
"""),
    ("human", "对话内容：\n{conversation_history}"),
])