"""build agent that join llm and searchtool together"""

from langchain.agents import create_agent

from hr_assistant import config


def create_hr_agent(llm, tools):
    """create agent that join llm and searchtool together"""
    return create_agent(
        model=llm,
        tools=tools,
    system_prompt=config.SYSTEM_PROMPT,    )