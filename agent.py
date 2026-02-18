import os
import logging
import google.cloud.logging

from dotenv import load_dotenv
from google.adk import Agent
from google.adk.agents import SequentialAgent, ParallelAgent, LoopAgent
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.langchain_tool import LangchainTool
from google.adk.models import Gemini
from google.adk.tools import exit_loop
from google.genai import types

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper


load_dotenv()

cloud_logging_client = google.cloud.logging.Client()
cloud_logging_client.setup_logging()

MODEL_NAME = os.getenv("MODEL")
RETRY_OPTIONS = types.HttpRetryOptions(initial_delay=1, attempts=5)

def append_to_state(tool_context: ToolContext, field: str, content: str) -> dict:
    existing = tool_context.state.get(field, [])
    tool_context.state[field] = existing + [content]
    logging.info(f"[STATE UPDATE] {field} appended.")
    return {"status": "success"}


def write_file(tool_context: ToolContext, filename: str, content: str) -> dict:
    directory = "historical_court_reports"
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, f"{filename}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logging.info(f"[FILE WRITTEN] {path}")
    return {"status": "success"}


wiki_tool = LangchainTool(
    tool=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
)


admirer = Agent(
    name="admirer",
    model=Gemini(model=MODEL_NAME, retry_options=RETRY_OPTIONS),
    description="Researches only positive achievements.",
    instruction="""
    TOPIC:
    { topic? }

    INSTRUCTIONS:
    - Use Wikipedia tool.
    - Search using keywords like:
      "{topic} achievements"
      "{topic} reforms"
      "{topic} legacy positive"
    - Collect ONLY positive contributions or achievements.
    - Summarize in bullet points.
    - Use append_to_state tool to store results in 'pos_data'.
    """,
    tools=[wiki_tool, append_to_state],
)


critic = Agent(
    name="critic",
    model=Gemini(model=MODEL_NAME, retry_options=RETRY_OPTIONS),
    description="Researches only controversies and negative aspects.",
    instruction="""
    TOPIC:
    { topic? }

    INSTRUCTIONS:
    - Use Wikipedia tool.
    - Search using keywords like:
      "{topic} controversy"
      "{topic} criticism"
      "{topic} failures"
    - Collect ONLY criticisms or negative aspects.
    - Summarize in bullet points.
    - Use append_to_state tool to store results in 'neg_data'.
    """,
    tools=[wiki_tool, append_to_state],
)


investigation_team = ParallelAgent(
    name="investigation_team",
    sub_agents=[admirer, critic],
)


judge = Agent(
    name="judge",
    model=Gemini(model=MODEL_NAME, retry_options=RETRY_OPTIONS),
    description="Ensures balanced evidence before verdict.",
    instruction="""
    TOPIC:
    { topic? }

    POSITIVE DATA:
    { pos_data? }

    NEGATIVE DATA:
    { neg_data? }

    INSTRUCTIONS:
    - If either side has fewer than 3 meaningful points,
      DO NOT exit.
    - Instead explain which side needs deeper research.
    - If both sides are sufficiently detailed and balanced,
      call the exit_loop tool.
    - Do NOT summarize final verdict here.
    """,
    tools=[exit_loop],
)


trial_loop = LoopAgent(
    name="trial_loop",
    description="Runs investigation until balanced.",
    sub_agents=[
        investigation_team,
        judge
    ],
    max_iterations= 5,
)


verdict_writer = Agent(
    name="verdict_writer",
    model=Gemini(model=MODEL_NAME, retry_options=RETRY_OPTIONS),
    description="Writes balanced historical report.",
    instruction="""
    TOPIC:
    { topic? }

    POSITIVE DATA:
    { pos_data? }

    NEGATIVE DATA:
    { neg_data? }

    INSTRUCTIONS:
    - Write a neutral comparative historical analysis.
    - Structure as:

      Case: {topic}

      Positive Contributions:
      ...

      Criticisms & Controversies:
      ...

      Balanced Historical Assessment:
      ...

    - Use write_file tool.
    - Filename must be the topic name.
    """,
    tools=[write_file],
)


historical_court = SequentialAgent(
    name="historical_court",
    sub_agents=[
        trial_loop,
        verdict_writer
    ],
)

root_agent = Agent(
    name="historical_court_root",
    model=Gemini(model=MODEL_NAME, retry_options=RETRY_OPTIONS),
    description="Entry point of Historical Court system.",
    instruction="""
    Ask user for a historical figure or event.
    When user responds:
    - Use append_to_state to store it in 'topic'
    - Then transfer to historical_court agent.
    """,
    tools=[append_to_state],
    sub_agents=[historical_court],
)
