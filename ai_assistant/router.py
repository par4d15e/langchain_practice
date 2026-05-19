"""
FastAPI 路由定义 - AI Assistant API
"""

from fastapi import APIRouter, Depends, HTTPException
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from sqlalchemy.orm import Session

from .dependencies import engine, get_db, get_llm
from .model import Base
from .schema import ChatRequest, ChatResponse, ConversationHistoryResponse
from .service import AIAssistantService

# 初始化数据库表
Base.metadata.create_all(bind=engine)

router = APIRouter(
    prefix="/ai-assistant",
    tags=["AI Assistant"],
    responses={404: {"description": "Not found"}},
)


# 定义示例工具
@tool
def get_weather(city: str) -> str:
    """查询指定城市的实时天气情况"""
    return f"{city}今天天气晴朗，温度25°C，适合外出活动。"


@tool
def calculate(expression: str) -> str:
    """计算数学表达式，支持加减乘除和括号"""
    try:
        result = eval(expression)
        return f"计算结果：{expression} = {result}"
    except Exception as e:
        return f"计算错误：{str(e)}"


def get_service(
    db: Session = Depends(get_db), llm: ChatOpenAI = Depends(get_llm)
) -> AIAssistantService:
    """获取 AI 助手服务实例"""
    return AIAssistantService(llm=llm, db=db)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest, service: AIAssistantService = Depends(get_service)
):
    """基础聊天接口"""
    try:
        response = service.chat(
            message=request.message,
            user_id=request.user_id,
            conversation_id=request.conversation_id,
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat-with-tools", response_model=ChatResponse)
async def chat_with_tools(
    request: ChatRequest, service: AIAssistantService = Depends(get_service)
):
    """带工具调用的聊天接口"""
    try:
        tools = [get_weather, calculate]
        response = service.chat_with_tools(
            message=request.message,
            user_id=request.user_id,
            conversation_id=request.conversation_id,
            tools=tools,
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/conversations/{conversation_id}", response_model=ConversationHistoryResponse
)
async def get_conversation_history(
    conversation_id: str, service: AIAssistantService = Depends(get_service)
):
    """获取会话历史"""
    history = service.get_conversation_history(conversation_id)
    if not history:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return ConversationHistoryResponse(
        conversation_id=conversation_id, messages=history
    )


@router.get("/conversations/{conversation_id}/summary")
async def get_conversation_summary(
    conversation_id: str, service: AIAssistantService = Depends(get_service)
):
    """获取会话摘要"""
    history = service.get_conversation_history(conversation_id)
    if not history:
        raise HTTPException(status_code=404, detail="Conversation not found")

    summary = service.summarize_conversation(conversation_id)
    return {"conversation_id": conversation_id, "summary": summary}


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str, service: AIAssistantService = Depends(get_service)
):
    """删除会话"""
    success = service.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete conversation")

    return {"message": "Conversation deleted successfully"}


@router.get("/tools")
async def list_tools():
    """列出可用工具"""
    tools = [get_weather, calculate]
    return {
        "tools": [
            {"name": tool.name, "description": tool.description} for tool in tools
        ]
    }
