import gradio as gr

from src.module.agent.finance_agent import (
    add_account,
    get_accounts,
    update_account,
    add_transaction,
    get_transactions,
    get_subscriptions,
    add_subscription,
)
from src.module.agent.event_agent import (
    add_event,
    get_events,
    update_event,
)


def mcp_endpoints_tab():
    with gr.Group("MCP Endpoints List", visible=False):
        gr.Interface(
            fn=get_events,
            inputs=[
                gr.Textbox(label="Text", placeholder="Enter text here..."),
            ],
            outputs=[],
            visible=False,
            title=get_events.name,
            description=get_events.description,
        )
