from smolagents import (
    WebSearchTool,
    InferenceClientModel,
    CodeAgent,
    ToolCallingAgent,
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

from src.module.agent.model import openai_model, ollama_model, nebius_model
from src.module.agent.persona import get_fused_system_prompt
from src.module.db.db import SessionLocal
from src.module.event.models import Event


@tool
def add_event(
    name: str,
    description: str = "",
    tags: list[str] = None,
    period: str = "one-time",
) -> str:
    """
    Add a new event to the system.

    Args:
        name (str): Name of the event.
        description (str, optional): Description of the event. Defaults to "".
        tags (list[str], optional): List of tags for the event.
            Defaults to None.
        period (str, optional): Period of the event ('one-time', 'recurring').
            Defaults to 'one-time'.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        event_date = datetime.now()
        event = Event(
            name=name,
            description=description,
            tags=",".join(tags) if tags else None,
            date=event_date,
            period=period,
        )
        session.add(event)
        session.commit()
        return (
            f"Event '{name}' added successfully for "
            f"{event_date.strftime('%Y-%m-%d')}."
        )
    except Exception as e:
        session.rollback()
        return f"Failed to add event: {e}"
    finally:
        session.close()


@tool
def update_event(
    event_id: int,
    name: str = None,
    description: str = None,
    tags: list[str] = None,
    period: str = None,
) -> str:
    """
    Update an existing event by ID.
    Get the events listed by `get_events` tool and then update the event \
    with the given ID.

    Args:
        event_id (int): The ID of the event to update.
        name (str, optional): New name for the event. Defaults to None.
        description (str, optional): New description. Defaults to None.
        tags (list[str], optional): New list of tags. Defaults to None.
        date (str, optional): New date in 'YYYY-MM-DD' format.
            Defaults to None.
        period (str, optional): New period ('one-time', 'recurring').
            Defaults to None.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        event = session.query(Event).filter(Event.id == event_id).first()
        if not event:
            return f"Event with id {event_id} not found."
        if name is not None:
            event.name = name
        if description is not None:
            event.description = description
        if tags is not None:
            event.tags = ",".join(tags)
        if period is not None:
            event.period = period
        session.commit()
        return f"Event '{event_id}' updated successfully."
    except Exception as e:
        session.rollback()
        return f"Failed to update event: {e}"
    finally:
        session.close()


@tool
def get_events(
    name: str = None,
    description: str = None,
) -> str:
    """
    Get or List events filtered by name, description, or date range.

    Args:
        name (str, optional): Filter by event name (substring match).
            Defaults to None.
        description (str, optional): Filter by event description \
            (substring match). Defaults to None.

    Returns:
        str: A formatted string listing events.
    """
    session = SessionLocal()
    try:
        query = session.query(Event)
        # Apply OR condition for name/description substring match
        if name and description:
            query = query.filter(
                or_(
                    Event.name.ilike(f"%{name}%"),
                    Event.description.ilike(f"%{description}%"),
                )
            )
        elif name:
            query = query.filter(Event.name.ilike(f"%{name}%"))
        elif description:
            query = query.filter(Event.description.ilike(f"%{description}%"))
        events = query.order_by(Event.date.desc()).all()
        if not events:
            return "No events found."
        result = [
            f"ID: {e.id}, Name: {e.name}, "
            f"Date: {e.date.strftime('%Y-%m-%d')}, "
            f"Desc: {e.description}, Period: {e.period}, Tags: {e.tags}"
            for e in events
        ]
        return "\n".join(result)
    except Exception as e:
        return f"Failed to fetch events: {e}"
    finally:
        session.close()


def get_event_agent(
    persona_key: str = "robot_assistant",
    level_key: str = "intermediate",
    model: InferenceClientModel = openai_model,
) -> ToolCallingAgent:
    """Create and return an event agent with event management tools."""
    return ToolCallingAgent(
        name="events_management",
        description="Runs and manage events, including adding, updating, and listing events for you. pass the complete user_query to be performed by the event agent, like adding, updating, or listing events and filtering them. Please NOTE that the argument name cane be `task` also.",
        tools=[add_event, update_event, get_events],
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
