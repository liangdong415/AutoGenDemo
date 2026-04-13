import asyncio

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import TextMentionTermination, MaxMessageTermination
from autogen_agentchat.teams import SelectorGroupChat
from autogen_core.models import ModelInfo
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Note: This example uses mock tools instead of real APIs for demonstration purposes

def search_web_tool(query: str) -> str:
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


def percentage_change_tool(start: float, end: float) -> float:
    return ((end - start) / start) * 100


async def main() -> None:
    model_info = ModelInfo(
        {
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "family": "Qwen",
            "structured_output": False,
            "multiple_system_messages": True,
        }
    )
    model_client = OpenAIChatCompletionClient(model="Qwen/Qwen3-235B-A22B-Thinking-2507",base_url="https://api.siliconflow.cn/v1",
                                              api_key="sk-ziewqwrmijzgnmqxyvsxpgzxclrqmnnycbuphkeuhytuoibc", model_info=model_info)

    web_search_agent = AssistantAgent(
        "WebSearchAgent",
        description="An agent for searching information on the web.",
        tools=[search_web_tool],
        model_client=model_client,
        system_message="""Use web search tool to find information.""",
    )

    data_analyst_agent = AssistantAgent(
        "DataAnalystAgent",
        description="An agent for performing calculations.",
        model_client=model_client,
        tools=[percentage_change_tool],
        system_message="""Use tool to perform calculation. If you have not seen the data, ask for it.""",
    )

    selector_prompt = """Select an agent to perform task.

    {roles}

    Current conversation context:
    {history}

    Read the above conversation, then select an agent from {participants} to perform the next task.
    When the task is complete, let the user approve or disapprove the task.
    """

    text_mention_termination = TextMentionTermination("TERMINATE")
    max_messages_termination = MaxMessageTermination(max_messages=25)
    termination = text_mention_termination | max_messages_termination

    team = SelectorGroupChat(
        [web_search_agent, data_analyst_agent],
        model_client=model_client,
        termination_condition=termination,  # Use the same termination condition as before.
        selector_prompt=selector_prompt,
        allow_repeated_speaker=True,
    )

    task = "Who was the Miami Heat player with the highest points in the 2006-2007 season, and what was the percentage change in his total rebounds between the 2007-2008 and 2008-2009 seasons?"

    stream = team.run_stream(task=task)
    async for message in stream:
        print(message)

asyncio.run(main())