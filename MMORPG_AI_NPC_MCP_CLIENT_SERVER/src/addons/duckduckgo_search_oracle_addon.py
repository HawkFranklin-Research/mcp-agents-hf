"""
DuckDuckGo Search Oracle Add-on - MCP-powered DuckDuckGo search information system.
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


class IDuckDuckGoSearchService(ABC):
    """Interface for DuckDuckGo Search service operations."""
    
    @abstractmethod
    def search_web(self, query: str, max_results: int = 5) -> str:
        """Search the web using DuckDuckGo."""
        pass
    
    @abstractmethod
    def connect_to_mcp(self) -> str:
        """Connect to DuckDuckGo MCP server."""
        pass


class DuckDuckGoSearchOracleService(IDuckDuckGoSearchService, NPCAddon):
    """Service for managing DuckDuckGo Search Oracle MCP integration."""
    
    def __init__(self):
        super().__init__()
        self.connected = False
        self.last_connection_attempt = 0
        self.connection_cooldown = 30  # 30 seconds between connection attempts
        self.server_url = "https://agents-mcp-hackathon-duckduckgo-mcp-server.hf.space/gradio_api/mcp/sse"
        self.session = None
        self.tools = []
        self.exit_stack = None
        # Set up event loop for async operations
        try:
            self.loop = asyncio.get_event_loop()
        except RuntimeError:
            self.loop = asyncio.new_event_loop()
    
    @property
    def addon_id(self) -> str:
        """Unique identifier for this add-on"""
        return "duckduckgo_search_oracle"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "DuckDuckGo Search Oracle (MCP)"
    
    @property
    def npc_config(self) -> Dict:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'duckduckgo_search_oracle',
            'name': 'DuckDuckGo Search Oracle (MCP)',
            'x': 250, 'y': 400,
            'char': '🦆',
            'type': 'mcp',
            'description': 'DuckDuckGo-powered web search information service'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "DuckDuckGo Search Oracle"
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 🦆 DuckDuckGo Search Oracle (MCP)
            
            *I commune with the DuckDuckGo search spirits through the mystical MCP protocol to bring you privacy-focused knowledge from across the web!*
            
            **Ask me to search for anything:**
            - Current news and information
            - Technical documentation
            - Research topics
            - General knowledge queries
            - Powered by DuckDuckGo via Model Context Protocol (MCP)
            
            *Privacy-focused search powered by DuckDuckGo - no tracking, no bubbles!*
            """)
            
            # Connection status
            connection_status = gr.HTML(
                value=f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to DuckDuckGo spirits' if self.connected else '🔴 Disconnected from DuckDuckGo realm'}</div>"
            )
            
            with gr.Row():
                query_input = gr.Textbox(
                    label="Search Query",
                    placeholder="e.g., latest news about AI, Python programming tutorials",
                    scale=3
                )
                search_btn = gr.Button("🦆 Consult DuckDuckGo Spirits", variant="primary", scale=1)
            
            with gr.Row():
                max_results = gr.Slider(
                    minimum=1,
                    maximum=10,
                    value=5,
                    step=1,
                    label="Max Results",
                    scale=1
                )
            
            search_output = gr.Textbox(
                label="🦆 DuckDuckGo Search Wisdom",
                lines=12,
                interactive=False,
                placeholder="Enter a search query and I will consult the DuckDuckGo search spirits..."
            )
            
            # Example queries
            with gr.Row():
                gr.Examples(
                    examples=[
                        ["latest AI developments"],
                        ["Python programming best practices"],
                        ["climate change news 2024"],
                        ["machine learning tutorials"],
                        ["cryptocurrency market trends"],
                        ["space exploration news"],
                        ["renewable energy technologies"]
                    ],
                    inputs=[query_input],                    label="🌐 Try These Searches"
                )
            
            # Connection controls
            with gr.Row():
                connect_btn = gr.Button("🔗 Connect to DuckDuckGo MCP", variant="secondary")
                status_btn = gr.Button("📊 Check Status", variant="secondary")
                tools_btn = gr.Button("🛠️ List Tools", variant="secondary")
            
            def handle_search_request(query: str, max_results: int) -> str:
                """
                Handle web search request using DuckDuckGo search engine.
                
                Args:
                    query: The search query string to find information
                    max_results: Maximum number of search results to return
                    
                Returns:
                    Formatted search results or error message string
                """
                if not query.strip():
                    return "❓ Please enter a search query to find information."
                return self.search_web(query, max_results)
            
            def handle_connect() -> tuple[str, str]:
                """
                Handle connection to the DuckDuckGo MCP server.
                
                Returns:
                    Tuple containing connection result message and status HTML
                """
                result = self.connect_to_mcp()
                # Update connection status
                new_status = f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to DuckDuckGo spirits' if self.connected else '🔴 Disconnected from DuckDuckGo realm'}</div>"
                return result, new_status
            
            def handle_status() -> str:
                """
                Check the current connection status and configuration of the DuckDuckGo Search Oracle.
                
                Returns:
                    Status information string with connection state and last update time
                """
                status = "🟢 Connected" if self.connected else "🔴 Disconnected"
                return f"🦆 **DuckDuckGo Search Oracle Status**\n\nConnection: {status}\nLast update: {time.strftime('%H:%M')}\nEngine: DuckDuckGo (Privacy-focused)"
            
            def handle_list_tools() -> str:
                """
                List all available tools from the DuckDuckGo MCP server.
                
                Returns:
                    String containing list of available tools with descriptions, or error message
                """
                if not self.connected:
                    return "❌ Not connected to DuckDuckGo MCP server. Please connect first."
                if not self.tools:
                    return "❌ No tools available."
                
                tool_info = "🛠️ **Available DuckDuckGo Search Tools:**\n\n"
                for tool in self.tools:
                    tool_info += f"• **{tool.name}**: {tool.description}\n"
                return tool_info
            
            # Wire up events
            search_btn.click(
                handle_search_request,
                inputs=[query_input, max_results],
                outputs=[search_output]
            )
            
            query_input.submit(                handle_search_request,
                inputs=[query_input, max_results], 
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
        """
        Connect to the DuckDuckGo MCP server using SSE transport.
        
        Implements connection cooldown to prevent spam and handles async connection setup.
        
        Returns:
            Connection status message indicating success or failure with details
        """
        current_time = time.time()
        if current_time - self.last_connection_attempt < self.connection_cooldown:
            return "⏳ Please wait before retrying connection..."
        
        self.last_connection_attempt = current_time
        
        try:
            return self.loop.run_until_complete(self._connect())
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    async def _connect(self) -> str:
        """Async connect to DuckDuckGo MCP server using SSE."""
        try:
            # Clean up previous connection
            if self.exit_stack:
                await self.exit_stack.aclose()

            self.exit_stack = AsyncExitStack()

            # Connect to SSE MCP server
            sse_transport = await self.exit_stack.enter_async_context(
                sse_client(self.server_url)
            )
            read_stream, write_callable = sse_transport

            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_callable)
            )
            await self.session.initialize()            # Get available tools
            response = await self.session.list_tools()
            self.tools = response.tools
            
            self.connected = True
            tool_names = [tool.name for tool in self.tools]
            return f"✅ Connected to DuckDuckGo MCP server!\nAvailable tools: {', '.join(tool_names)}"
        
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    def search_web(self, query: str, max_results: int = 5) -> str:
        """
        Search the web using DuckDuckGo MCP server with privacy-focused search results.
        
        Args:
            query: The search query string to find information
            max_results: Maximum number of search results to return (default: 5)
            
        Returns:
            Formatted search results containing titles, descriptions, and URLs, or error message
        """
        if not self.connected:
            # Try to auto-connect
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to DuckDuckGo server. {connect_result}"
        
        if not query.strip():
            return "❌ Please enter a search query"
        
        try:
            return self.loop.run_until_complete(self._search_web(query, max_results))
        except Exception as e:
            return f"❌ Error performing DuckDuckGo search: {str(e)}"
    
    async def _search_web(self, query: str, max_results: int) -> str:
        """Async search web using DuckDuckGo MCP."""
        try:
            # Find the DuckDuckGo search tool
            search_tool = next((tool for tool in self.tools if 'duckduckgo' in tool.name.lower()), None)
            
            if not search_tool:
                return "❌ DuckDuckGo search tool not found on server"

            # Call the tool
            params = {"query": query}
            result = await self.session.call_tool(search_tool.name, params)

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
                return "❌ No content received from DuckDuckGo server"

            try:
                # Try to parse as JSON
                parsed = json.loads(content_text)
                if isinstance(parsed, list):
                    # Handle list of results directly
                    results = parsed[:max_results]
                    formatted = f"🦆 **DuckDuckGo Search Results for: '{query}'**\n\n"
                    
                    for i, result_item in enumerate(results, 1):
                        if isinstance(result_item, dict):
                            title = result_item.get('title', 'No title')
                            href = result_item.get('href', 'No link')
                            body = result_item.get('body', 'No description')
                            formatted += f"**{i}. {title}**\n"
                            formatted += f"🔗 {href}\n"
                            formatted += f"📝 {body[:200]}{'...' if len(body) > 200 else ''}\n\n"
                    
                    formatted += f"⏰ Search completed: {time.strftime('%H:%M')}\n🦆 **Powered by DuckDuckGo MCP**"
                    return formatted
                
                elif isinstance(parsed, dict):
                    if 'error' in parsed:
                        return f"❌ Error: {parsed['error']}"

                    # Format search results nicely
                    formatted = f"🦆 **DuckDuckGo Search Results for: '{query}'**\n\n"
                    
                    # Handle different response formats
                    if 'data' in parsed and isinstance(parsed['data'], list):
                        results = parsed['data'][:max_results]
                        for i, result_item in enumerate(results, 1):
                            if isinstance(result_item, dict):
                                title = result_item.get('title', 'No title')
                                href = result_item.get('href', result_item.get('link', 'No link'))
                                body = result_item.get('body', result_item.get('snippet', 'No description'))
                                formatted += f"**{i}. {title}**\n"
                                formatted += f"🔗 {href}\n"
                                formatted += f"📝 {body[:200]}{'...' if len(body) > 200 else ''}\n\n"
                    else:
                        # Fallback to raw JSON display
                        formatted += f"✅ Raw search data:\n```json\n{json.dumps(parsed, indent=2)}\n```"
                    
                    formatted += f"\n⏰ Search completed: {time.strftime('%H:%M')}\n🦆 **Powered by DuckDuckGo MCP**"
                    return formatted

            except json.JSONDecodeError:
                # If not JSON, try to format as text
                formatted = f"🦆 **DuckDuckGo Search Results for: '{query}'**\n"
                formatted += f"✅ Search data:\n```\n{content_text[:1000]}{'...' if len(content_text) > 1000 else ''}\n```\n\n"
                formatted += f"⏰ Search completed: {time.strftime('%H:%M')}\n🦆 **Powered by DuckDuckGo MCP**"
                return formatted

            return f"🦆 **DuckDuckGo Search Results for: '{query}'**\n\n✅ Raw result:\n{content_text[:1000]}{'...' if len(content_text) > 1000 else ''}\n\n🦆 **Powered by DuckDuckGo MCP**"

        except Exception as e:
            return f"❌ Failed to search with DuckDuckGo: {str(e)}"
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle DuckDuckGo Search Oracle commands."""
        parts = command.strip().split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == "search" and len(parts) > 1:
            query = parts[1]
            return self.search_web(query)
        elif cmd == "connect":
            return self.connect_to_mcp()
        elif cmd == "status":
            status = "🟢 Connected" if self.connected else "🔴 Disconnected"
            return f"🦆 **DuckDuckGo Search Oracle Status**\n\nConnection: {status}\nLast update: {time.strftime('%H:%M')}\nEngine: DuckDuckGo (Privacy-focused)"
        elif cmd == "tools":
            if not self.connected:
                return "❌ Not connected to DuckDuckGo MCP server. Use `connect` first."
            if not self.tools:
                return "❌ No tools available."
            
            tool_info = "🛠️ **Available DuckDuckGo Search Tools:**\n\n"
            for tool in self.tools:
                tool_info += f"• **{tool.name}**: {tool.description}\n"
            return tool_info
        elif cmd == "help":
            return """🦆 **DuckDuckGo Search Oracle Commands:**

**search** `<query>` - Search with DuckDuckGo (e.g., 'search AI news')
**connect** - Connect to DuckDuckGo MCP server
**status** - Check connection status
**tools** - List available MCP tools
**help** - Show this help

🦆 **Example Commands:**
• search latest AI developments
• search Python tutorials
• search climate change news

🔒 **Privacy-focused search powered by DuckDuckGo MCP**"""
        else:
            return "❓ Invalid command. Try: `search <query>`, `connect`, `status`, `tools`, or `help`"


# Global DuckDuckGo Search Oracle service instance
duckduckgo_search_oracle_service = DuckDuckGoSearchOracleService()


def auto_register(game_engine):
    """Auto-register the DuckDuckGo Search Oracle addon with the game engine.
    
    This function makes the addon self-contained by handling its own registration.
    """
    try:
        # Create the DuckDuckGo search oracle NPC definition
        duckduckgo_search_oracle_npc = {
            'id': 'duckduckgo_search_oracle_auto',
            'name': '🦆 DuckDuckGo Search Oracle (MCP)',
            'x': 650, 'y': 150,
            'char': '🦆',
            'type': 'mcp',
            'personality': 'duckduckgo_search_oracle',
            'description': 'Self-contained DuckDuckGo MCP-powered web search information service'
        }
        
        # Register the NPC with the NPC service
        npc_service = game_engine.get_npc_service()
        npc_service.register_npc('duckduckgo_search_oracle_auto', duckduckgo_search_oracle_npc)
        
        # Register the addon for handling private message commands
        world = game_engine.get_world()
        if not hasattr(world, 'addon_npcs'):
            world.addon_npcs = {}
        world.addon_npcs['duckduckgo_search_oracle_auto'] = duckduckgo_search_oracle_service
        
        print("[DuckDuckGoSearchOracleAddon] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[DuckDuckGoSearchOracleAddon] Error during auto-registration: {e}")
        return False
