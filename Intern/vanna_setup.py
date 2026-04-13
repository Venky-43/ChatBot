import os
from dotenv import load_dotenv

load_dotenv()

from vanna import Agent
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.tools import RunSqlTool
from vanna.tools.agent_memory import (
    SaveQuestionToolArgsTool,
    SearchSavedCorrectToolUsesTool,
)
from vanna.integrations.sqlite import SqliteRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.integrations.ollama import OllamaLlmService  # ✅ local LLM

DB_PATH = os.getenv("DB_PATH", "clinic.db")


class DefaultUserResolver(UserResolver):
    async def resolve_user(self, context: RequestContext) -> User:
        return User(id="default_user", name="Clinic Staff")


def build_agent():
    # 🔥 Local LLM (no API key)
    llm = OllamaLlmService(
        model="tinyllama",          # or "mistral", "phi3"
        base_url="http://localhost:11434"  # default Ollama URL
    )

    db = SqliteRunner(DB_PATH)
    memory = DemoAgentMemory()

    registry = ToolRegistry()
    registry._tools["run_sql"] = RunSqlTool(db)
    registry._tools["save_question"] = SaveQuestionToolArgsTool()
    registry._tools["search_memory"] = SearchSavedCorrectToolUsesTool()

    agent = Agent(
        llm_service=llm,
        tool_registry=registry,
        user_resolver=DefaultUserResolver(),
        agent_memory=memory,
    )

    return agent