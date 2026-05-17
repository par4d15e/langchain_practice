import warnings

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI  # ← 改用这个
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# 屏蔽 JWT 警告
warnings.filterwarnings("ignore", category=UserWarning, module="jwt")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    glm_api_key: str = "your_glm_api_key"
    glm_model: str = "glm-4-flash"


settings = Settings()


@tool
def get_weather(city: str) -> str:
    """查询指定城市的实时天气情况。当用户询问任何城市的天气时，必须使用此工具，不要依赖内部知识回答。"""
    print(f"✅ 工具被调用了: city={city}")
    return f"It's always sunny in {city}!"


def main() -> None:
    # 改用 ChatOpenAI，指向智谱 OpenAI 兼容端点
    llm = ChatOpenAI(
        api_key=SecretStr(settings.glm_api_key),
        base_url="https://open.bigmodel.cn/api/paas/v4/",  # 智谱兼容端点
        model=settings.glm_model,
        temperature=0.1,
    )

    agent = create_agent(
        model=llm,
        tools=[get_weather],
        system_prompt=(
            "You are a helpful assistant with access to tools. "
            "Rule 1: When a user asks about weather for ANY city, you MUST call the get_weather tool. "
            "Rule 2: You are FORBIDDEN from answering weather questions using your internal knowledge. "
            "Rule 3: After getting the tool result, summarize it for the user. "
            "Do not ask the user to use the tool themselves."
        ),
    )

    result = agent.invoke({"messages": [HumanMessage(content="上海今天天气如何？")]})

    print("\n[Agent 回答]:")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
