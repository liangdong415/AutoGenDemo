"""
LangChain create_agent 基础示例
使用 LangChain 1.0 最新 API
"""
import asyncio
import os

import certifi

# Fix SSL certificate issue on Windows
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI


@tool
def search_web_tool(query: str) -> str:
    """Search for information on the web."""
    if "2006-2007" in query:
        return """Here are the total points scored by Miami Heat players in the 2006-2007 season:
        Udonis Haslem: 844 points
        Dwayne Wade: 1397 points
        James Posey: 550 points
        ...
        """
    elif "2007-2008" in query:
        return "The number of total rebounds for Dwayne Wade in the Miami Heat season 2007-2008 is 214."
    elif "2008-2009" in query:
        return "The number of total rebounds for Dwayne Wade in the Miami Heat season 2008-2009 is 398."
    return "No data found."


@tool
def percentage_change_tool(start: float, end: float) -> float:
    """Calculate the percentage change between two values."""
    return ((end - start) / start) * 100


async def main() -> None:
    # Initialize the model
    model = ChatOpenAI(
        model="Qwen/Qwen3-235B-A22B-Thinking-2507",
        base_url="https://api.siliconflow.cn/v1",
        api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc",
        temperature=0,
    )

    # Create agent with tools using the latest create_agent API
    agent = create_agent(
        model,
        tools=[search_web_tool, percentage_change_tool],
        system_prompt="You are a helpful assistant that can search for information and perform calculations. Use tools as needed. Provide clear and concise answers.",
    )

    # Define the task
    task = "Who was the Miami Heat player with the highest points in the 2006-2007 season, and what was the percentage change in his total rebounds between the 2007-2008 and 2008-2009 seasons?"

    # Stream the agent execution
    print("Processing task...")
    print("=" * 80)

    async for step in agent.astream(
        {"messages": [{"role": "user", "content": task}]},
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()

    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
