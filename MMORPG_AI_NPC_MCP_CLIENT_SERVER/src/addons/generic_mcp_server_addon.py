import random
import asyncio
import gradio as gr
from mcp import ClientSession
from mcp.client.sse import sse_client
from contextlib import AsyncExitStack
from ..interfaces.npc_addon import NPCAddon

# Define approximate game world dimensions
#TODO this seems wrong, should come fromt game config
GAME_WIDTH = 800
GAME_HEIGHT = 600

class GenericMCPServerAddon(NPCAddon):
    """
    Generic MCP Server NPC-Addon instantiated per MCP-search result.
    Expected config JSON keys:
      - space_id: str         unique HF Space identifier
      - title: str            display name for the addon
      - author: str           author/organization of the space
      - mcp_server_url: str   SSE endpoint for MCP integration
      - description: str      optional descriptive text
      - version: str          optional version tag
    """
    
    def __init__(self, config: dict):
        # metadata from search result
        self.name        = config.get("title", config.get("space_id", "MCP Server"))
          # Create a rich description from available data
        space_id = config.get("space_id", "Unknown")
        author = config.get("author", "unknown")
        tools_count = config.get("mcp_tools_count", 0)
        likes = config.get("likes", 0)
        
        # Get tool information from mcp_schema if available
        tool_info = []
        mcp_schema = config.get("mcp_schema", {})
        if mcp_schema and "tools" in mcp_schema:
            tools = mcp_schema["tools"][:3]  # Show first 3 tools
            for tool in tools:
                tool_name = tool.get("name", "").replace(f"{space_id.replace('/', '_').replace('-', '_')}_", "")
                tool_desc = tool.get("description", "")
                if tool_name:
                    if tool_desc:
                        tool_info.append(f"  • {tool_name}: {tool_desc}")
                    else:
                        tool_info.append(f"  • {tool_name}")
        
        # Build description with available info
        desc_parts = []
        desc_parts.append(f"🔌 MCP Server: {space_id}")
        desc_parts.append(f"👤 Author: {author}")
        if tools_count > 0:
            desc_parts.append(f"🛠️ Tools Available: {tools_count}")
            if tool_info:
                desc_parts.extend(tool_info)
                if tools_count > 3:
                    desc_parts.append(f"  ... and {tools_count - 3} more tools")
        if likes > 0:
            desc_parts.append(f"❤️ Likes: {likes}")
        desc_parts.append("💬 Chat with this NPC to use MCP tools!")
        
        self.description = "\n".join(desc_parts)
        self.version     = config.get("version", "auto")
        self.author      = author
        self.mcp_url     = config.get("mcp_server_url")
        # initialize tool list
        self.tools       = []
        self.connected   = False        # random placement within game world
        # Choose different characters based on the type of MCP server
        if "weather" in self.name.lower():
            self.character = "🌤️"
        elif "sentiment" in self.name.lower():
            self.character = "😊"
        elif "chat" in self.name.lower():
            self.character = "💬"
        elif "search" in self.name.lower():
            self.character = "🔍"
        else:
            self.character = "🔌"
        x = random.randint(0, GAME_WIDTH)
        y = random.randint(0, GAME_HEIGHT)
        self.position    = (x, y)
        self.npc_name    = self.name
        # prepare event loop and session
        try:
            self.loop = asyncio.get_event_loop()
        except RuntimeError:
            self.loop = asyncio.new_event_loop()
        
        self.session    = None
        self.exit_stack = None
        
        # Try to connect immediately to populate tool information
        self._initial_connect()
        
        # register
        super().__init__()
    
    def _initial_connect(self):
        """Try to connect immediately to get tool information for better descriptions"""
        try:
            if self.mcp_url:
                print(f"[MCP] Attempting initial connection to {self.name}...")
                result = self.connect_to_mcp()
                if "✅" in result:
                    print(f"[MCP] {self.name} connected successfully with {len(self.tools)} tools")
                else:
                    print(f"[MCP] {self.name} connection failed: {result}")
        except Exception as e:
            print(f"[MCP] Initial connection failed for {self.name}: {e}")
            # Don't fail NPC creation if connection fails
            pass
    
    @property
    def addon_id(self) -> str:
        return self.name.lower().replace(" ", "_")

    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return self.name

    @property
    def ui_tab_name(self) -> str:
        return f"🔌 {self.name}"

    @property
    def npc_config(self) -> dict:
        return {
            'id':   self.addon_id,
            'name': self.npc_name,
            'x':    self.position[0],
            'y':    self.position[1],
            'char': self.character,
            'type': 'mcp',
            'description': self.description
        }

    def on_startup(self):
        """Connect on engine startup - retry if initial connection failed"""
        if not self.connected:
            print(f"[MCP] Retrying connection for {self.name} on startup...")
            result = self.connect_to_mcp()
            if "✅" in result:
                print(f"[MCP] {self.name} startup connection successful")
            else:
                print(f"[MCP] {self.name} startup connection failed: {result}")
        else:
            print(f"[MCP] {self.name} already connected with {len(self.tools)} tools")

    def connect_to_mcp(self) -> str:
        """Synchronously connect to MCP server via SSE"""
        try:
            return self.loop.run_until_complete(self._connect())
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {e}"

    async def _connect(self) -> str:
        # setup SSE client
        if self.exit_stack:
            await self.exit_stack.aclose()
        self.exit_stack = AsyncExitStack()
        rs, ws = await self.exit_stack.enter_async_context(sse_client(self.mcp_url))
        self.session = await self.exit_stack.enter_async_context(ClientSession(rs, ws))
        await self.session.initialize()
        resp = await self.session.list_tools()
        self.tools = resp.tools
        self.connected = True
        return f"✅ Connected to {self.name}, {len(self.tools)} tools available"

    def handle_command(self, player_id: str, command: str) -> str:
        """Handle player commands for this MCP server."""
        if not self.connected:
            connect_result = self.connect_to_mcp()
            if "❌" in connect_result:
                return connect_result
        
        if not self.tools:
            return f"❌ No tools available for {self.name}"
        
        # Parse command to extract tool name and parameters
        parts = command.strip().split()
        if not parts:
            return self._show_available_tools()
        
        # Check for help command
        if parts[0].lower() in ['help', '?', 'tools']:
            return self._show_available_tools()
        
        # Try to find matching tool
        tool_name = parts[0]
        matching_tools = [t for t in self.tools if tool_name.lower() in t.name.lower()]
        
        if not matching_tools:
            return f"❌ Tool '{tool_name}' not found. Available tools:\n{self._show_available_tools()}"
        
        tool = matching_tools[0]
        
        # Extract parameters from command
        params = {}
        if len(parts) > 1:
            # Join remaining parts as a single input parameter
            text_input = ' '.join(parts[1:])
            
            # Try to determine the correct parameter name from tool schema
            if hasattr(tool, 'inputSchema') and tool.inputSchema:
                schema_props = tool.inputSchema.get('properties', {})
                # Common parameter names to try
                param_names = ['prompt', 'input', 'text', 'query', 'user_input', 'message']
                for param_name in param_names:
                    if param_name in schema_props:
                        params[param_name] = text_input
                        break
                else:
                    # If no common names found, use the first string property
                    for prop_name, prop_def in schema_props.items():
                        if prop_def.get('type') == 'string':
                            params[prop_name] = text_input
                            break
            else:
                # Fallback to common parameter names
                params['input'] = text_input
        
        try:
            result = self.loop.run_until_complete(self.session.call_tool(tool.name, params))
            content = getattr(result, 'content', result)
            if isinstance(content, list):
                return "".join(getattr(item, 'text', str(item)) for item in content)
            return getattr(content, 'text', str(content))
        except Exception as e:
            return f"❌ Error calling {tool.name}: {e}"
    
    def _show_available_tools(self) -> str:
        """Show available tools and their descriptions."""
        if not self.tools:
            return f"❌ No tools available for {self.name}"
        
        tool_list = []
        tool_list.append(f"🛠️ **Available Tools for {self.name}:**")
        tool_list.append("")
        
        for i, tool in enumerate(self.tools, 1):
            tool_name = tool.name.replace(f"{self.name.replace('-', '_')}_", "")  # Remove prefix
            description = getattr(tool, 'description', 'No description available')
            tool_list.append(f"{i}. **{tool_name}**")
            if description:
                tool_list.append(f"   {description}")
            
            # Show input schema if available
            if hasattr(tool, 'inputSchema') and tool.inputSchema:
                props = tool.inputSchema.get('properties', {})
                if props:
                    required_params = []
                    optional_params = []
                    for param_name, param_def in props.items():
                        param_type = param_def.get('type', 'unknown')
                        param_desc = param_def.get('description', '')
                        param_info = f"{param_name} ({param_type})"
                        if param_desc:
                            param_info += f": {param_desc}"
                        
                        if param_name in tool.inputSchema.get('required', []):
                            required_params.append(param_info)
                        else:
                            optional_params.append(param_info)
                    
                    if required_params:
                        tool_list.append(f"   📋 Required: {', '.join(required_params)}")
                    if optional_params:
                        tool_list.append(f"   📄 Optional: {', '.join(optional_params)}")
            
            tool_list.append("")
        
        tool_list.append("💡 **Usage:** `<tool_name> <parameters>`")
        tool_list.append("💡 **Example:** `single_image_generation create a sunset landscape`")
        tool_list.append("💡 **Help:** Type `help` or `tools` to see this list")
        
        return "\n".join(tool_list)

    def get_interface(self) -> gr.Component:
        with gr.Column() as interface:
            gr.Markdown(f"## 🔌 {self.name}")
            gr.Markdown(f"**Author:** {self.author}")
            gr.Markdown(f"**MCP Server:** {self.mcp_url}")
            
            # Connection status
            status_text = "✅ Connected" if self.connected else "❌ Not Connected"
            tool_count = len(self.tools) if self.tools else 0
            gr.Markdown(f"**Status:** {status_text} | **Tools Available:** {tool_count}")
            
            # Show available tools if connected
            if self.connected and self.tools:
                with gr.Accordion("🛠️ Available Tools", open=False):
                    tools_info = self._show_available_tools()
                    gr.Markdown(tools_info)
            
            # Interactive command interface
            gr.Markdown("### 💬 Interact with MCP Server")
            
            with gr.Row():
                cmd_in = gr.Textbox(
                    label="Command", 
                    placeholder="Type 'help' to see available tools or '<tool_name> <parameters>' to use a tool",
                    scale=4
                )
                btn = gr.Button("▶️ Send", scale=1)
            
            out = gr.Textbox(label="Response", lines=8, max_lines=20)
            
            # Show help by default if not connected
            def initial_response():
                if self.connected:
                    return self._show_available_tools()
                else:
                    return f"MCP server not connected. Try sending any command to trigger connection."
            
            interface.load(fn=initial_response, outputs=[out])
            btn.click(lambda c: self.handle_command(None, c), inputs=[cmd_in], outputs=[out])
            
        return interface

# no manual registration needed; instantiating this class auto-registers the NPC-addon.

# In-memory store for spawned MCP NPC instances
_spawned_mcp_npcs = {}

def register_mcp_results_as_npcs(results_json: list) -> list:
    """Instantiate GenericMCPServerAddon for each result and register as NPCs"""
    created_ids = []
    from ..core.game_engine import GameEngine
    engine = GameEngine()
    npc_service = engine.get_npc_service()
    world = engine.get_world()

    print(f"[DEBUG] register_mcp_results_as_npcs called with {len(results_json)} results")
    
    for i, item in enumerate(results_json):
        try:
            print(f"[DEBUG] Processing item {i}: {item}")
            addon = GenericMCPServerAddon(item)
            print(f"[DEBUG] Created addon with ID: {addon.addon_id}")
            _spawned_mcp_npcs[addon.addon_id] = addon
            npc_service.register_npc(addon.addon_id, addon.npc_config)
            if not hasattr(world, 'addon_npcs'):
                world.addon_npcs = {}
            world.addon_npcs[addon.addon_id] = addon
            addon.on_startup()
            created_ids.append(addon.addon_id)
            print(f"[DEBUG] Successfully created NPC: {addon.addon_id}")
        except Exception as e:
            print(f"[DEBUG] Failed to create NPC from item {i}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print(f"[DEBUG] register_mcp_results_as_npcs returning: {created_ids}")
    return created_ids

def list_active_mcp_npcs() -> dict:
    """Return info for all currently spawned MCP NPCs"""
    info = {}
    for aid, addon in _spawned_mcp_npcs.items():
        info[aid] = {
            'name': addon.npc_name,
            'connected': addon.connected,
            'tools_count': len(getattr(addon, 'tools', [])),
            'position': getattr(addon, 'position', None),
            'mcp_url': getattr(addon, 'mcp_url', addon.mcp_url if hasattr(addon, 'mcp_url') else None),
            'author': getattr(addon, 'author', None)
        }
    return info

def remove_mcp_npc(npc_id: str) -> bool:
    """Remove a single spawned MCP NPC by its addon ID"""
    addon = _spawned_mcp_npcs.pop(npc_id, None)
    if addon:
        try:
            addon.on_shutdown()
        except Exception:
            pass
        return True
    return False

def clear_all_mcp_npcs() -> int:
    """Remove all spawned MCP NPCs and return count"""
    count = len(_spawned_mcp_npcs)
    for addon in list(_spawned_mcp_npcs.values()):
        try:
            addon.on_shutdown()
        except Exception:
            pass
    _spawned_mcp_npcs.clear()
    return count
