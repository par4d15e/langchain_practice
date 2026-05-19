"""
AI Assistant API - 主入口文件
基于 LangChain v0.1+ 和 FastAPI
"""

import warnings

from fastapi import FastAPI

from ai_assistant import ai_assistant_router

# 屏蔽警告
warnings.filterwarnings("ignore", category=UserWarning, module="jwt")
warnings.filterwarnings("ignore", category=DeprecationWarning)

app = FastAPI(
    title="AI Assistant API",
    description="基于 LangChain v0.1+ 和 FastAPI 的 AI 助手服务，支持工具调用",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 注册路由
app.include_router(ai_assistant_router)


@app.get("/")
async def root():
    """健康检查接口"""
    return {"message": "AI Assistant API is running", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
