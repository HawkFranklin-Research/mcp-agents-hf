import os
import re
import shutil
from pathlib import Path

from smolagents.agents import MultiStepAgent
from smolagents.utils import _is_package_available
from src.interface.ui_about_finario import about_finario

import gradio as gr
from smolagents import stream_to_gradio
from src.module.agent.manager_agent import get_manager_agent
from src.interface.ui_mcp_endpoints import mcp_endpoints_tab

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


class GradioUI:
    def __init__(self, agent: MultiStepAgent, file_upload_folder: str | None = None):
        if not _is_package_available("gradio"):
            raise ModuleNotFoundError(
                "Please install 'gradio' extra to use the GradioUI: `pip install 'smolagents[gradio]'`"
            )
        self.agent = agent
        self.file_upload_folder = (
            Path(file_upload_folder) if file_upload_folder is not None else None
        )
        self.name = getattr(agent, "name") or "Agent interface"
        self.description = getattr(agent, "description", None)
        if self.file_upload_folder is not None:
            if not self.file_upload_folder.exists():
                self.file_upload_folder.mkdir(parents=True, exist_ok=True)

    def interact_with_agent(self, prompt, messages, session_state):

        # Get the agent type from the template agent
        # if "agent" not in session_state:
        #     session_state["agent"] = self.agent

        session_state["agent"] = self.agent

        try:
            messages.append(
                gr.ChatMessage(role="user", content=prompt, metadata={"status": "done"})
            )
            yield messages

            for msg in stream_to_gradio(
                session_state["agent"], task=prompt, reset_agent_memory=False
            ):
                if isinstance(msg, gr.ChatMessage):
                    messages[-1].metadata["status"] = "done"
                    messages.append(msg)
                elif isinstance(msg, str):  # Then it's only a completion delta
                    msg = msg.replace("<", r"\<").replace(
                        ">", r"\>"
                    )  # HTML tags seem to break Gradio Chatbot
                    if messages[-1].metadata["status"] == "pending":
                        messages[-1].content = msg
                    else:
                        messages.append(
                            gr.ChatMessage(
                                role="assistant",
                                content=msg,
                                metadata={"status": "pending"},
                            )
                        )
                yield messages

            yield messages
        except Exception as e:
            yield messages
            raise gr.Error(f"Error in interaction: {str(e)}")

    def upload_file(self, file, file_uploads_log, allowed_file_types=None):
        """
        Handle file uploads, default allowed types are .pdf, .docx, and .txt
        """

        if file is None:
            return gr.Textbox(value="No file uploaded", visible=True), file_uploads_log

        if allowed_file_types is None:
            allowed_file_types = [".pdf", ".docx", ".txt"]

        file_ext = os.path.splitext(file.name)[1].lower()
        if file_ext not in allowed_file_types:
            return gr.Textbox("File type disallowed", visible=True), file_uploads_log

        # Sanitize file name
        original_name = os.path.basename(file.name)
        sanitized_name = re.sub(
            r"[^\w\-.]", "_", original_name
        )  # Replace any non-alphanumeric, non-dash, or non-dot characters with underscores

        # Save the uploaded file to the specified folder
        file_path = os.path.join(
            self.file_upload_folder, os.path.basename(sanitized_name)
        )
        shutil.copy(file.name, file_path)

        return gr.Textbox(
            f"File uploaded: {file_path}", visible=True
        ), file_uploads_log + [file_path]

    def log_user_message(self, text_input, file_uploads_log):

        return (
            text_input
            + (
                f"\nYou have been provided with these files, which might be helpful or not: {file_uploads_log}"
                if len(file_uploads_log) > 0
                else ""
            ),
            "",
            gr.Button(interactive=False),
        )

    def launch(self, share: bool = True, **kwargs):
        self.create_app().launch(debug=True, share=share, **kwargs)

    def create_app(self):

        with gr.Blocks(theme="ocean", fill_height=True) as demo:
            # Add session state to store session-specific data
            session_state = gr.State({})
            stored_messages = gr.State([])
            file_uploads_log = gr.State([])

            # If an upload folder is provided, enable the upload feature
            if self.file_upload_folder is not None:
                upload_file = gr.File(label="Upload a file")
                upload_status = gr.Textbox(
                    label="Upload Status", interactive=False, visible=False
                )
                upload_file.change(
                    self.upload_file,
                    [upload_file, file_uploads_log],
                    [upload_status, file_uploads_log],
                )

            # Main chat interface
            chatbot = gr.Chatbot(
                label="Agent",
                type="messages",
                avatar_images=(
                    None,
                    "src/asset/agent.webp",
                ),
                resizeable=True,
                scale=1,
                latex_delimiters=[
                    {"left": r"$$", "right": r"$$", "display": True},
                    {"left": r"$", "right": r"$", "display": False},
                    {"left": r"\[", "right": r"\]", "display": True},
                    {"left": r"\(", "right": r"\)", "display": False},
                ],
            )

            with gr.Row():
                with gr.Column(scale=1, min_width=300):
                    text_input = gr.Textbox(
                        lines=3,
                        label="Chat Message",
                        container=False,
                        placeholder="Enter your prompt here and press Shift+Enter or click the Ask button",
                    )
                with gr.Column(scale=0, min_width=100):
                    submit_btn = gr.Button(
                        "Ask",
                        variant="primary",
                    )

            # Set up event handlers
            text_input.submit(
                self.log_user_message,
                [text_input, file_uploads_log],
                [stored_messages, text_input, submit_btn],
            ).then(
                self.interact_with_agent,
                [stored_messages, chatbot, session_state],
                [chatbot],
            ).then(
                lambda: (
                    gr.Textbox(
                        interactive=True,
                        placeholder="Enter your prompt here and press Shift+Enter or the button",
                    ),
                    gr.Button(interactive=True),
                ),
                None,
                [text_input, submit_btn],
            )

            submit_btn.click(
                self.log_user_message,
                [text_input, file_uploads_log],
                [stored_messages, text_input, submit_btn],
            ).then(
                self.interact_with_agent,
                [stored_messages, chatbot, session_state],
                [chatbot],
            ).then(
                lambda: (
                    gr.Textbox(
                        interactive=True,
                        placeholder="Enter your prompt here and press Shift+Enter or the button",
                    ),
                    gr.Button(interactive=True),
                ),
                None,
                [text_input, submit_btn],
            )
            # Example prompts for quick access
            example_prompts = [
                "Show me list of my events.",
                "add an expense of $100 for groceries",
                "I got salary today of $5000, add it to my income.",
                "search for events related to birthday",
                "What is my total expenditure?",
                "analyze my spending habits",
                "today I need to visit a doctor, add it to my events.",
                "What is my current balance in my Citigroup account?",
                "Plan a birthday party as per my income and expenditure.",
                "how much I spent on groceries?",
                "What are my current subscriptions?",
                "I want to save $1000 for a vacation next year, how can I achieve that?",
                "Get my events and transactions and analyze them",
                "I need to visit onsite office, how it can impact my finances?",
                "I want to invest in stocks, what are my options?",
                "I would go for a party event, how much I can spend?",
                "can you analyse the events and transactions and tell what events caused more spending?",
                "I want to buy a new car, how can I afford it? based on my current income and expenses. and suggest how my expenses can be reduced to afford it.",
            ]

            with gr.Column():
                gr.Markdown("#### Example Prompts (click to use):")
                examples = gr.Dataset(
                    components=[gr.Textbox(visible=False)],
                    samples=[[ex] for ex in example_prompts],
                    type="index",
                    label="Prompt Examples",
                    headers=["Prompt"],
                    samples_per_page=len(example_prompts),
                    visible=True,
                    # interactive=True,
                )

            def set_example_prompt(evt: gr.SelectData):
                return evt.value[0]

            examples.select(
                set_example_prompt,
                None,
                [text_input],
            )
            gr.HTML(
                """
                <div style="text-align: center; font-size: 12px; color: orange;">
                    If any Error occurs, probably the API Key might not be set or reached the limit.
                    </div>
                    """
            )

        return demo


def chatinterface_tab():
    with gr.Tab("Agent Chat Interface"):
        with gr.Row():
            with gr.Column():
                persona = gr.Radio(
                    [
                        ("Robot Assistant", "robot_assistant"),
                        ("Mom", "mom"),
                        ("Boy Friend", "boy_friend"),
                        ("Girl Friend", "girl_friend"),
                        ("Aggressive Manager", "aggressive_manager"),
                    ],
                    label="Advisor Persona",
                    value="robot_assistant",
                    info="Choose the persona for your AI advisor. This will influence the tone and style of responses.",
                )

            with gr.Column():
                comprehension = gr.Radio(
                    [
                        ("Novice", "novice"),
                        ("Intermediate", "intermediate"),
                        ("Expert", "expert"),
                    ],
                    label="Comprehension Level",
                    value="novice",
                    info="Choose your financial knowledge level. This will help tailor the responses to your understanding.",
                )

        chat_app = GradioUI(
            get_manager_agent(
                persona_key=persona.value,
                level_key=comprehension.value,
            )
        )

        def reload_chat_app(persona_val, comp_val):
            manager_agent = get_manager_agent(
                persona_key=persona_val,
                level_key=comp_val,
            )
            print(
                f"Reloading chat app with persona: {persona_val}, comprehension: {comp_val}"
            )
            return chat_app.__setattr__("agent", manager_agent)

        comprehension.change(
            reload_chat_app,
            inputs=[persona, comprehension],
        )
        persona.change(
            reload_chat_app,
            inputs=[persona, comprehension],
        )
        chat_app.create_app()
        about_finario()
        mcp_endpoints_tab()
