"""
Hugging Face Hub Oracle Add-on - MCP-powered Hugging Face Hub integration.
"""

import time
import json
import random
import string
import asyncio
from typing import Dict, List, Optional
import gradio as gr
from abc import ABC, abstractmethod
from mcp import ClientSession
from mcp.client.sse import sse_client
from contextlib import AsyncExitStack

from ..interfaces.npc_addon import NPCAddon


class IHuggingFaceHubService(ABC):
    """Interface for Hugging Face Hub service operations."""
    
    @abstractmethod
    def search_models(self, query: str, task: str = None, library: str = None) -> str:
        """Search for ML models."""
        pass
    
    @abstractmethod
    def search_datasets(self, query: str, author: str = None, tags: str = None) -> str:
        """Search for datasets."""
        pass
    
    @abstractmethod
    def search_papers(self, query: str) -> str:
        """Search for ML research papers."""
        pass
    
    @abstractmethod
    def search_spaces(self, query: str) -> str:
        """Search for AI Apps/Spaces."""
        pass
    
    @abstractmethod
    def connect_to_mcp(self) -> str:
        """Connect to Hugging Face Hub MCP server."""
        pass


class HuggingFaceHubOracleService(IHuggingFaceHubService, NPCAddon):
    """Service for managing Hugging Face Hub Oracle MCP integration."""
    
    def __init__(self):
        super().__init__()
        self.connected = False
        self.last_connection_attempt = 0
        self.connection_cooldown = 30  # 30 seconds between connection attempts
        self.server_url = "https://huggingface.co/mcp"
        self.session = None
        self.tools = []
        self.exit_stack = None
        self.hf_token = None  # Will need to be configured
        # Set up event loop for async operations
        try:
            self.loop = asyncio.get_event_loop()
        except RuntimeError:
            self.loop = asyncio.new_event_loop()
    
    @property
    def addon_id(self) -> str:
        """Unique identifier for this add-on"""
        return "huggingface_hub_oracle"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "Hugging Face Hub Oracle (MCP)"
    
    @property
    def npc_config(self) -> Dict:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'huggingface_hub_oracle',
            'name': 'Hugging Face Hub Oracle (MCP)',
            'x': 500, 'y': 150,
            'char': '🤗',
            'type': 'mcp',
            'description': 'Hugging Face Hub-powered ML models, datasets, papers, and spaces search service'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "Hugging Face Hub Oracle"
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 🤗 Hugging Face Hub Oracle (MCP)
            
            *I commune with the Hugging Face Hub spirits through the mystical MCP protocol to bring you the best ML models, datasets, papers, and AI spaces!*
            
            **Ask me to find:**
            - 🤖 **Models**: ML models with task and library filters
            - 📊 **Datasets**: Datasets with author and tag filters  
            - 📄 **Papers**: ML research papers via semantic search
            - 🚀 **Spaces**: AI Apps and demos via semantic search
            - 🔍 **Details**: Detailed information about specific models/datasets
            
            *Powered by Hugging Face Hub via Model Context Protocol (MCP)*
            
            **Note**: Requires HF token configuration for full functionality
            """)
            
            # Connection status
            connection_status = gr.HTML(
                value=f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to Hugging Face Hub spirits' if self.connected else '🔴 Disconnected from HF Hub realm'}</div>"
            )
            
            # HF Token configuration
            with gr.Row():
                hf_token_input = gr.Textbox(
                    label="🔑 Hugging Face Token",
                    placeholder="hf_...",
                    type="password",
                    scale=3
                )
                set_token_btn = gr.Button("🔑 Set Token", variant="secondary", scale=1)
            
            with gr.Tabs():
                # Models Tab
                with gr.TabItem("🤖 Models"):
                    with gr.Row():
                        model_query = gr.Textbox(
                            label="Model Search Query",
                            placeholder="e.g., text classification, image generation, language model",
                            scale=2
                        )
                        model_task = gr.Textbox(
                            label="Task Filter (optional)",
                            placeholder="e.g., text-classification, image-to-text",
                            scale=1
                        )
                        model_library = gr.Textbox(
                            label="Library Filter (optional)", 
                            placeholder="e.g., transformers, diffusers, pytorch",
                            scale=1
                        )
                    search_models_btn = gr.Button("🤖 Search Models", variant="primary")
                
                # Datasets Tab
                with gr.TabItem("📊 Datasets"):
                    with gr.Row():
                        dataset_query = gr.Textbox(
                            label="Dataset Search Query",
                            placeholder="e.g., image classification, natural language processing",
                            scale=2
                        )
                        dataset_author = gr.Textbox(
                            label="Author Filter (optional)",
                            placeholder="e.g., huggingface, microsoft",
                            scale=1
                        )
                        dataset_tags = gr.Textbox(
                            label="Tags Filter (optional)",
                            placeholder="e.g., computer-vision, nlp",
                            scale=1
                        )
                    search_datasets_btn = gr.Button("📊 Search Datasets", variant="primary")
                
                # Papers Tab
                with gr.TabItem("📄 Papers"):
                    papers_query = gr.Textbox(
                        label="Research Papers Search Query",
                        placeholder="e.g., transformer architecture, diffusion models, reinforcement learning",
                        scale=3
                    )
                    search_papers_btn = gr.Button("📄 Search Papers", variant="primary")
                
                # Spaces Tab
                with gr.TabItem("🚀 Spaces"):
                    spaces_query = gr.Textbox(
                        label="AI Spaces Search Query", 
                        placeholder="e.g., image generator, chatbot, text-to-speech",
                        scale=3
                    )
                    search_spaces_btn = gr.Button("🚀 Search Spaces", variant="primary")
            
            # Results output
            search_output = gr.Textbox(
                label="🤗 Hugging Face Hub Wisdom",
                lines=15,
                interactive=False,
                placeholder="Use the tabs above to search for models, datasets, papers, or spaces..."
            )
            
            # Example queries
            with gr.Row():
                gr.Examples(
                    examples=[
                        ["GPT language models", "text-generation", "transformers"],
                        ["image classification models", "image-classification", "pytorch"], 
                        ["sentiment analysis", "text-classification", ""],
                        ["stable diffusion", "text-to-image", "diffusers"],
                        ["whisper speech recognition", "automatic-speech-recognition", ""]
                    ],
                    inputs=[model_query, model_task, model_library],
                    label="🤖 Try These Model Searches"
                )            # Connection controls            with gr.Row():
                connect_btn = gr.Button("🔗 Connect to HF Hub MCP", variant="secondary")
                status_btn = gr.Button("📊 Check Status", variant="secondary")
                tools_btn = gr.Button("🛠️ List Tools", variant="secondary")
            def handle_set_token(token: str) -> str:
                """
                Set the Hugging Face API token for authenticated access to Hub resources.
                
                Args:
                    token: The Hugging Face API token for authenticated access
                    
                Returns:
                    Success or error message string
                """
                if token.strip():
                    self.hf_token = token.strip()
                    return "✅ Hugging Face token configured successfully!"
                return "❌ Please provide a valid HF token"
            
            def handle_search_models(query: str, task: str, library: str) -> str:
                """
                Search for machine learning models on Hugging Face Hub with optional task and library filters.
                
                Args:
                    query: Search query for models (required)
                    task: Task type filter (e.g., text-generation, image-classification)
                    library: Library filter (e.g., transformers, pytorch, tensorflow)
                    
                Returns:
                    Formatted search results or error message
                """
                if not query.strip():
                    return "❓ Please enter a model search query."
                return self.search_models(query, task if task.strip() else None, library if library.strip() else None)
            
            def handle_search_datasets(query: str, author: str, tags: str):
                """Search for datasets on Hugging Face Hub with optional author and tags filters."""
                if not query.strip():
                    return "❓ Please enter a dataset search query."
                return self.search_datasets(query, author if author.strip() else None, tags if tags.strip() else None)
            
            def handle_search_papers(query: str):
                """Search for machine learning research papers on Hugging Face Hub."""
                if not query.strip():
                    return "❓ Please enter a papers search query."
                return self.search_papers(query)
            
            def handle_search_spaces(query: str):
                """Search for AI applications and Spaces on Hugging Face Hub."""
                if not query.strip():
                    return "❓ Please enter a spaces search query."
                return self.search_spaces(query)
            
            def handle_connect():
                """Connect to the Hugging Face Hub MCP server."""
                result = self.connect_to_mcp()
                # Update connection status
                new_status = f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to Hugging Face Hub spirits' if self.connected else '🔴 Disconnected from HF Hub realm'}</div>"
                return result, new_status
            
            def handle_status():
                """Check the current connection status and configuration of the Hugging Face Hub Oracle."""
                status = "🟢 Connected" if self.connected else "🔴 Disconnected"
                token_status = "✅ Configured" if self.hf_token else "❌ Not set"
                return f"🤗 **Hugging Face Hub Oracle Status**\n\nConnection: {status}\nHF Token: {token_status}\nLast update: {time.strftime('%H:%M')}\nAvailable: Models, Datasets, Papers, Spaces"
            
            def handle_list_tools():
                """List all available tools from the Hugging Face Hub MCP server."""
                if not self.connected:
                    return "❌ Not connected to Hugging Face Hub MCP server. Please connect first."
                if not self.tools:
                    return "❌ No tools available."
                
                tool_info = "🛠️ **Available Hugging Face Hub Tools:**\n\n"
                for tool in self.tools:
                    tool_info += f"• **{tool.name}**: {tool.description}\n"
                return tool_info
            
            # Wire up events
            set_token_btn.click(
                handle_set_token,
                inputs=[hf_token_input],
                outputs=[search_output]
            )
            
            search_models_btn.click(
                handle_search_models,
                inputs=[model_query, model_task, model_library],
                outputs=[search_output]
            )
            
            search_datasets_btn.click(
                handle_search_datasets,
                inputs=[dataset_query, dataset_author, dataset_tags],
                outputs=[search_output]
            )
            
            search_papers_btn.click(
                handle_search_papers,
                inputs=[papers_query],
                outputs=[search_output]
            )
            
            search_spaces_btn.click(
                handle_search_spaces,
                inputs=[spaces_query],
                outputs=[search_output]
            )
            
            connect_btn.click(
                handle_connect,
                outputs=[search_output, connection_status]
            )
            
            status_btn.click(
                handle_status,
                outputs=[search_output]
            )
            
            tools_btn.click(
                handle_list_tools,
                outputs=[search_output]
            )
        
        return interface
    
    def connect_to_mcp(self) -> str:
        """Connect to Hugging Face Hub MCP server."""
        current_time = time.time()
        if current_time - self.last_connection_attempt < self.connection_cooldown:
            return "⏳ Please wait before retrying connection..."
        
        self.last_connection_attempt = current_time
        
        if not self.hf_token:
            return "❌ Please configure your Hugging Face token first using the token field above."
        
        try:
            return self.loop.run_until_complete(self._connect())
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    async def _connect(self) -> str:
        """Async connect to Hugging Face Hub MCP server."""
        try:
            # Clean up previous connection
            if self.exit_stack:
                await self.exit_stack.aclose()

            self.exit_stack = AsyncExitStack()

            # Connect to MCP server with authorization header
            headers = {
                "Authorization": f"Bearer {self.hf_token}"
            }
            
            # Note: This is a simplified connection example
            # The actual HF MCP server might use different connection methods
            sse_transport = await self.exit_stack.enter_async_context(
                sse_client(self.server_url, headers=headers)
            )
            read_stream, write_callable = sse_transport

            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_callable)
            )
            await self.session.initialize()

            # Get available tools
            response = await self.session.list_tools()
            self.tools = response.tools

            self.connected = True
            tool_names = [tool.name for tool in self.tools]
            return f"✅ Connected to Hugging Face Hub MCP server!\nAvailable tools: {', '.join(tool_names)}"

        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    def search_models(self, query: str, task: str = None, library: str = None) -> str:
        """Search for ML models using Hugging Face Hub MCP server"""
        if not self.connected:
            # Try to auto-connect
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to Hugging Face Hub server. {connect_result}"
        
        try:
            return self.loop.run_until_complete(self._search_models(query, task, library))
        except Exception as e:
            return f"❌ Error searching models: {str(e)}"
    
    async def _search_models(self, query: str, task: str = None, library: str = None) -> str:
        """Async search models using HF Hub MCP."""
        try:
            # Find the model search tool
            search_tool = next((tool for tool in self.tools if 'model' in tool.name.lower() and 'search' in tool.name.lower()), None)
            
            if not search_tool:
                return "❌ Model search tool not found on server"

            # Build parameters
            params = {"query": query}
            if task:
                params["task"] = task
            if library:
                params["library"] = library

            # Call the tool
            result = await self.session.call_tool(search_tool.name, params)
            
            return self._format_search_results(result, "Models", query)

        except Exception as e:
            return f"❌ Failed to search models: {str(e)}"
    
    def search_datasets(self, query: str, author: str = None, tags: str = None) -> str:
        """Search for datasets using Hugging Face Hub MCP server"""
        if not self.connected:
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to Hugging Face Hub server. {connect_result}"
        
        try:
            return self.loop.run_until_complete(self._search_datasets(query, author, tags))
        except Exception as e:
            return f"❌ Error searching datasets: {str(e)}"
    
    async def _search_datasets(self, query: str, author: str = None, tags: str = None) -> str:
        """Async search datasets using HF Hub MCP."""
        try:
            # Find the dataset search tool
            search_tool = next((tool for tool in self.tools if 'dataset' in tool.name.lower() and 'search' in tool.name.lower()), None)
            
            if not search_tool:
                return "❌ Dataset search tool not found on server"

            # Build parameters
            params = {"query": query}
            if author:
                params["author"] = author
            if tags:
                params["tags"] = tags

            # Call the tool
            result = await self.session.call_tool(search_tool.name, params)
            
            return self._format_search_results(result, "Datasets", query)

        except Exception as e:
            return f"❌ Failed to search datasets: {str(e)}"
    
    def search_papers(self, query: str) -> str:
        """Search for ML research papers using Hugging Face Hub MCP server"""
        if not self.connected:
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to Hugging Face Hub server. {connect_result}"
        
        try:
            return self.loop.run_until_complete(self._search_papers(query))
        except Exception as e:
            return f"❌ Error searching papers: {str(e)}"
    
    async def _search_papers(self, query: str) -> str:
        """Async search papers using HF Hub MCP."""
        try:
            # Find the papers search tool
            search_tool = next((tool for tool in self.tools if 'paper' in tool.name.lower() and 'search' in tool.name.lower()), None)
            
            if not search_tool:
                return "❌ Papers search tool not found on server"

            # Call the tool
            params = {"query": query}
            result = await self.session.call_tool(search_tool.name, params)
            
            return self._format_search_results(result, "Papers", query)

        except Exception as e:
            return f"❌ Failed to search papers: {str(e)}"
    
    def search_spaces(self, query: str) -> str:
        """Search for AI Spaces using Hugging Face Hub MCP server"""
        if not self.connected:
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to Hugging Face Hub server. {connect_result}"
        
        try:
            return self.loop.run_until_complete(self._search_spaces(query))
        except Exception as e:
            return f"❌ Error searching spaces: {str(e)}"
    
    async def _search_spaces(self, query: str) -> str:
        """Async search spaces using HF Hub MCP."""
        try:
            # Find the spaces search tool
            search_tool = next((tool for tool in self.tools if 'space' in tool.name.lower() and 'search' in tool.name.lower()), None)
            
            if not search_tool:
                return "❌ Spaces search tool not found on server"

            # Call the tool
            params = {"query": query}
            result = await self.session.call_tool(search_tool.name, params)
            
            return self._format_search_results(result, "Spaces", query)

        except Exception as e:
            return f"❌ Failed to search spaces: {str(e)}"
    
    def _format_search_results(self, result, search_type: str, query: str) -> str:
        """Format search results from MCP response."""
        try:
            # Extract content properly
            content_text = ""
            if hasattr(result, 'content') and result.content:
                if isinstance(result.content, list):
                    for content_item in result.content:
                        if hasattr(content_item, 'text'):
                            content_text += content_item.text
                        elif hasattr(content_item, 'content'):
                            content_text += str(content_item.content)
                        else:
                            content_text += str(content_item)
                elif hasattr(result.content, 'text'):
                    content_text = result.content.text
                else:
                    content_text = str(result.content)

            if not content_text:
                return f"❌ No {search_type.lower()} found for query: '{query}'"

            # Try to parse as JSON for structured results
            try:
                parsed = json.loads(content_text)
                if isinstance(parsed, list):
                    formatted = f"🤗 **{search_type} Search Results for: '{query}'**\n\n"
                    
                    for i, item in enumerate(parsed[:5], 1):  # Limit to top 5 results
                        if isinstance(item, dict):
                            # Format based on search type
                            if search_type == "Models":
                                name = item.get('name', item.get('modelId', 'Unknown'))
                                downloads = item.get('downloads', 'N/A')
                                task = item.get('pipeline_tag', item.get('task', 'N/A'))
                                formatted += f"**{i}. {name}**\n"
                                formatted += f"📈 Downloads: {downloads}\n"
                                formatted += f"🎯 Task: {task}\n"
                                formatted += f"🔗 https://huggingface.co/{name}\n\n"
                            
                            elif search_type == "Datasets":
                                name = item.get('name', item.get('id', 'Unknown'))
                                downloads = item.get('downloads', 'N/A')
                                size = item.get('size', 'N/A')
                                formatted += f"**{i}. {name}**\n"
                                formatted += f"📊 Downloads: {downloads}\n"
                                formatted += f"💾 Size: {size}\n"
                                formatted += f"🔗 https://huggingface.co/datasets/{name}\n\n"
                            
                            elif search_type == "Papers":
                                title = item.get('title', 'Unknown')
                                authors = item.get('authors', ['Unknown'])
                                paper_id = item.get('id', '')
                                formatted += f"**{i}. {title}**\n"
                                formatted += f"👥 Authors: {', '.join(authors) if isinstance(authors, list) else authors}\n"
                                formatted += f"🔗 https://huggingface.co/papers/{paper_id}\n\n"
                            
                            elif search_type == "Spaces":
                                name = item.get('name', item.get('id', 'Unknown'))
                                sdk = item.get('sdk', 'N/A')
                                likes = item.get('likes', 'N/A')
                                formatted += f"**{i}. {name}**\n"
                                formatted += f"⚙️ SDK: {sdk}\n"
                                formatted += f"❤️ Likes: {likes}\n"
                                formatted += f"🔗 https://huggingface.co/spaces/{name}\n\n"
                    
                    formatted += f"⏰ Search completed: {time.strftime('%H:%M')}\n🤗 **Powered by Hugging Face Hub MCP**"
                    return formatted
            
            except json.JSONDecodeError:
                pass

            # Fallback: return formatted raw content
            formatted = f"🤗 **{search_type} Search Results for: '{query}'**\n\n"
            formatted += f"```\n{content_text[:1500]}{'...' if len(content_text) > 1500 else ''}\n```\n\n"
            formatted += f"⏰ Search completed: {time.strftime('%H:%M')}\n🤗 **Powered by Hugging Face Hub MCP**"
            return formatted

        except Exception as e:
            return f"❌ Error formatting {search_type.lower()} results: {str(e)}"
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle Hugging Face Hub Oracle commands."""
        parts = command.strip().split(' ', 2)
        cmd = parts[0].lower()
        
        if cmd == "models" and len(parts) > 1:
            query = parts[1]
            return self.search_models(query)
        elif cmd == "datasets" and len(parts) > 1:
            query = parts[1]
            return self.search_datasets(query)
        elif cmd == "papers" and len(parts) > 1:
            query = parts[1]
            return self.search_papers(query)
        elif cmd == "spaces" and len(parts) > 1:
            query = parts[1]
            return self.search_spaces(query)
        elif cmd == "connect":
            return self.connect_to_mcp()
        elif cmd == "status":
            status = "🟢 Connected" if self.connected else "🔴 Disconnected"
            token_status = "✅ Configured" if self.hf_token else "❌ Not set"
            return f"🤗 **Hugging Face Hub Oracle Status**\n\nConnection: {status}\nHF Token: {token_status}\nLast update: {time.strftime('%H:%M')}\nAvailable: Models, Datasets, Papers, Spaces"
        elif cmd == "tools":
            if not self.connected:
                return "❌ Not connected to Hugging Face Hub MCP server. Use `connect` first."
            if not self.tools:
                return "❌ No tools available."
            
            tool_info = "🛠️ **Available Hugging Face Hub Tools:**\n\n"
            for tool in self.tools:
                tool_info += f"• **{tool.name}**: {tool.description}\n"
            return tool_info
        elif cmd == "help":
            return """🤗 **Hugging Face Hub Oracle Commands:**

**models** `<query>` - Search for ML models (e.g., 'models text classification')
**datasets** `<query>` - Search for datasets (e.g., 'datasets image classification')
**papers** `<query>` - Search for research papers (e.g., 'papers transformer')
**spaces** `<query>` - Search for AI spaces/apps (e.g., 'spaces chatbot')
**connect** - Connect to Hugging Face Hub MCP server
**status** - Check connection and token status
**tools** - List available MCP tools
**help** - Show this help

🤗 **Example Commands:**
• models GPT language models
• datasets computer vision
• papers attention mechanism
• spaces image generator

🔑 **Note**: Configure HF token via UI for full functionality"""
        else:
            return "❓ Invalid command. Try: `models <query>`, `datasets <query>`, `papers <query>`, `spaces <query>`, `connect`, `status`, `tools`, or `help`"


# Global Hugging Face Hub Oracle service instance
huggingface_hub_oracle_service = HuggingFaceHubOracleService()


def auto_register(game_engine):
    """Auto-register the Hugging Face Hub Oracle addon with the game engine.
    
    This function makes the addon self-contained by handling its own registration.
    """
    try:
        # Create the Hugging Face Hub oracle NPC definition
        huggingface_hub_oracle_npc = {
            'id': 'huggingface_hub_oracle_auto',
            'name': '🤗 Hugging Face Hub Oracle (MCP)',
            'x': 300, 'y': 150,
            'char': '🤗',
            'type': 'mcp',
            'personality': 'huggingface_hub_oracle',
            'description': 'Self-contained Hugging Face Hub MCP-powered ML models, datasets, papers, and spaces search service'
        }
        
        # Register the NPC with the NPC service
        npc_service = game_engine.get_npc_service()
        npc_service.register_npc('huggingface_hub_oracle_auto', huggingface_hub_oracle_npc)
        
        # Register the addon for handling private message commands
        world = game_engine.get_world()
        if not hasattr(world, 'addon_npcs'):
            world.addon_npcs = {}
        world.addon_npcs['huggingface_hub_oracle_auto'] = huggingface_hub_oracle_service
        
        print("[HuggingFaceHubOracleAddon] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[HuggingFaceHubOracleAddon] Error during auto-registration: {e}")
        return False
