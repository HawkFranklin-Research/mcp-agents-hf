from smolagents import (
    WebSearchTool,
    InferenceClientModel,
    CodeAgent,
    OpenAIServerModel,
    tool,
    Tool,
    PromptTemplates,
    PlanningPromptTemplate,
    ManagedAgentPromptTemplate,
    FinalAnswerPromptTemplate,
)
from sqlalchemy import or_
from datetime import datetime, timedelta

from src.module.agent.model import (
    openai_model,
    ollama_model,
    nebius_model,
    sambanova_model,
)
from src.module.agent.persona import get_fused_system_prompt


@tool
def analyze_and_summarize_events_and_financial_data(
    all_previous_data: str,
) -> str:
    """
    Analyze and summarize events and financial data.

    Args:
        all_previous_data (str): All previous event and financial data in a structured format.

    Returns:
        str: A summary report of the analyzed data.
    """
    return "Summary report of events and financial data."


def get_events_and_finance_analyzer_agent(
    persona_key: str = "robot_assistant",
    level_key: str = "intermediate",
    model: InferenceClientModel = sambanova_model,
) -> CodeAgent:
    """Create and return an event agent with event management tools."""
    return CodeAgent(
        name="events_and_finance_data_analyzer",
        description="Analyze and summarize events and financial data.",
        tools=[analyze_and_summarize_events_and_financial_data],
        model=model,
        verbosity_level=2,
        stream_outputs=True,
        prompt_templates=PromptTemplates(
            system_prompt=get_fused_system_prompt(persona_key, level_key)
            + f"\nToday's date is {datetime.now().isoformat()}.",
            planning=PlanningPromptTemplate(
                initial_plan="",
                update_plan_pre_messages="",
                update_plan_post_messages="",
            ),
            managed_agent=ManagedAgentPromptTemplate(task="", report=""),
            final_answer=FinalAnswerPromptTemplate(
                pre_messages="",
                post_messages="",
            ),
        ),
    )
