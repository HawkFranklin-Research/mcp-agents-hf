from smolagents import (
    CodeAgent,
    WebSearchTool,
    InferenceClientModel,
    ToolCallingAgent,
    OpenAIServerModel,
    tool,
    PromptTemplates,
    PlanningPromptTemplate,
    ManagedAgentPromptTemplate,
    FinalAnswerPromptTemplate,
)

from datetime import datetime

from src.module.agent.model import openai_model, ollama_model, nebius_model
from src.module.agent.finance_agent import (
    get_finance_agent,
    add_account,
    get_accounts,
    update_account,
    add_transaction,
    get_transactions,
    get_subscriptions,
    add_subscription,
)
from src.module.agent.event_agent import (
    get_event_agent,
    add_event,
    get_events,
    update_event,
)
from src.module.agent.event_and_finance_analyzer_agent import (
    analyze_and_summarize_events_and_financial_data,
    get_events_and_finance_analyzer_agent,
)
from src.module.agent.persona import get_fused_system_prompt


def get_manager_agent(
    persona_key: str = "robot_assistant",
    level_key: str = "intermediate",
    model: InferenceClientModel = openai_model,
) -> ToolCallingAgent:
    """Create and return a manager agent that can manage other agents."""

    event_agent = get_event_agent(
        persona_key=persona_key,
        level_key=level_key,
        model=openai_model,
    )
    finance_agent = get_finance_agent(
        persona_key=persona_key,
        level_key=level_key,
        model=openai_model,
    )
    events_and_finance_analyzer_agent = get_events_and_finance_analyzer_agent(
        persona_key=persona_key,
        level_key=level_key,
        model=openai_model,
    )

    return ToolCallingAgent(
        tools=[
            add_event,
            get_events,
            update_event,
            add_account,
            get_accounts,
            update_account,
            add_transaction,
            get_transactions,
            get_subscriptions,
            add_subscription,
            analyze_and_summarize_events_and_financial_data,
        ],
        model=model,
        managed_agents=[event_agent, finance_agent, events_and_finance_analyzer_agent],
        verbosity_level=2,
        stream_outputs=True,
        prompt_templates=PromptTemplates(
            system_prompt=(
                get_fused_system_prompt(persona_key, level_key)
                + "\nYou are a manager agent that can assign and manage other "
                + "agents and give tasks to them and execute to get results"
                + f"\nToday's date is {datetime.now().isoformat()}."
            ),
            planning=PlanningPromptTemplate(
                initial_plan="",
                update_plan_pre_messages="",
                update_plan_post_messages="",
            ),
            managed_agent=ManagedAgentPromptTemplate(
                task=""" 
            You are a manager agent that can assign and manage other agents and give tasks to them and execute to get results the prompt or task is complete user query to be performed by the agent,
            """,
                report="",
            ),
            final_answer=FinalAnswerPromptTemplate(pre_messages="", post_messages=""),
        ),
    )
