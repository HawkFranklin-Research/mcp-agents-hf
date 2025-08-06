import gradio as gr
from src.config import load_dotenv

from src.interface.ui_chatinterface import chatinterface_tab
from src.config.style import style
from src.module.db.db_init import create_tables_and_seed

# Load environment variables from .env
load_dotenv()

with gr.Blocks(title="Finario", css=style, theme=gr.themes.Ocean()) as demo:
    gr.Markdown(
        """
    <div class="header">
        <h1>✨ Finario - AI Agent & MCP</h1>
        <p>
            An AI (Multi)Agent that manages, analyzes, reasons and assists you in your Financial decisions with a unique blend of life events and
            scenarios that you might go through.
            In other words, it is an AI-powered Agent which uniquely blends your Financial and Events data and
            provides personalized insights and recommendations and run tasks.
        </p>
    </div>
    """
    )
    with gr.Tabs():
        chatinterface_tab()
    gr.Markdown(
        """
    ---
    <div style="text-align: center; font-size: 14px;">
        <p>✨ Finario - Powered by AI Agents & MCP</p>
    </div>
    """
    )

if __name__ == "__main__":
    create_tables_and_seed()
    demo.launch(mcp_server=True)
