"""
Weather Oracle Add-on - MCP-powered weather information system.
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


class IWeatherService(ABC):
    """Interface for Weather service operations."""
    
    @abstractmethod
    def get_weather(self, location: str) -> str:
        """Get weather information for a location."""
        pass
    
    @abstractmethod
    def connect_to_mcp(self) -> str:
        """Connect to MCP weather server."""
        pass


class WeatherOracleService(IWeatherService, NPCAddon):
    """Service for managing Weather Oracle MCP integration."""
    
    def __init__(self):
        super().__init__()
        self.connected = False
        self.last_connection_attempt = 0
        self.connection_cooldown = 30  # 30 seconds between connection attempts
        self.server_url = "https://chris4k-weather.hf.space/gradio_api/mcp/sse"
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
        return "weather_oracle"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "Weather Oracle (MCP)"
    
    @property
    def npc_config(self) -> Dict:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'weather_oracle',
            'name': 'Weather Oracle (MCP)',
            'x': 150, 'y': 300,
            'char': '🌤️',
            'type': 'mcp',
            'description': 'MCP-powered weather information service'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "Weather Oracle"
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 🌤️ Weather Oracle (MCP)
            
            *I commune with the weather spirits through the mystical MCP protocol to bring you weather wisdom from across the realms!*
            
            **Ask me about weather in any city:**
            - Current conditions and temperature
            - Real-time weather data from global sources
            - Powered by Model Context Protocol (MCP)
            
            *Format: "City, Country" (e.g., "Berlin, Germany")*
            """)
            
            # Connection status
            connection_status = gr.HTML(
                value=f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to weather spirits' if self.connected else '🔴 Disconnected from weather realm'}</div>"
            )
            
            with gr.Row():
                location_input = gr.Textbox(
                    label="Location",
                    placeholder="e.g., Berlin, Germany",
                    scale=3
                )
                get_weather_btn = gr.Button("🌡️ Consult Weather Spirits", variant="primary", scale=1)
            
            weather_output = gr.Textbox(
                label="🌤️ Weather Wisdom",
                lines=8,
                interactive=False,
                placeholder="Enter a location and I will consult the weather spirits..."
            )
            
            # Example locations
            with gr.Row():
                gr.Examples(
                    examples=[
                        ["Berlin, Germany"],
                        ["Tokyo, Japan"], 
                        ["New York, USA"],
                        ["London, UK"],
                        ["Sydney, Australia"],
                        ["Paris, France"],
                        ["Moscow, Russia"]
                    ],
                    inputs=[location_input],
                    label="🌍 Try These Locations"
                )
              # Connection controls
            with gr.Row():
                connect_btn = gr.Button("🔗 Connect to MCP", variant="secondary")
                status_btn = gr.Button("📊 Check Status", variant="secondary")
            
            def handle_weather_request(location: str) -> str:
                """
                Handle weather information request for a specific location.
                
                Args:
                    location: The location name or coordinates for weather lookup
                    
                Returns:
                    Weather information string or error message
                """
                if not location.strip():
                    return "❓ Please enter a location to get weather information."
                return self.get_weather(location)
            
            def handle_connect() -> tuple[str, str]:
                """
                Handle connection to the Weather MCP server.
                
                Returns:
                    Tuple containing connection result message and status HTML
                """
                result = self.connect_to_mcp()
                # Update connection status
                new_status = f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to weather spirits' if self.connected else '🔴 Disconnected from weather realm'}</div>"
                return result, new_status
            
            def handle_status() -> str:
                """
                Check the current connection status and configuration of the Weather Oracle.
                
                Returns:
                    Status information string with connection state and last update time
                """
                status = "🟢 Connected" if self.connected else "🔴 Disconnected"
                return f"🌤️ **Weather Oracle Status**\n\nConnection: {status}\nLast update: {time.strftime('%H:%M')}"
            
            # Wire up events
            get_weather_btn.click(
                handle_weather_request,
                inputs=[location_input],
                outputs=[weather_output]
            )
            
            location_input.submit(
                handle_weather_request,
                inputs=[location_input], 
                outputs=[weather_output]
            )
            
            connect_btn.click(
                handle_connect,
                outputs=[weather_output, connection_status]
            )
            
            status_btn.click(
                handle_status,
                outputs=[weather_output]
            )
        
        return interface
    
    def connect_to_mcp(self) -> str:
        """Connect to MCP weather server."""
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
        """Async connect to MCP server using SSE."""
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
            return f"✅ Connected to weather MCP server!\nAvailable tools: {', '.join(tool_names)}"
        
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    def get_weather(self, location: str) -> str:
        """
        Get current weather information for a specific location using MCP weather server.
        
        Args:
            location: Location name, city with country, or coordinates for weather lookup
            
        Returns:
            Formatted weather information including temperature, conditions, humidity, etc., or error message
        """
        if not self.connected:
            # Try to auto-connect
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ Failed to connect to weather server. {connect_result}"
        
        if not location.strip():
            return "❌ Please enter a location (e.g., 'Berlin, Germany')"
        
        try:
            return self.loop.run_until_complete(self._get_weather(location))
        except Exception as e:
            return f"❌ Error getting weather: {str(e)}"
    
    async def _get_weather(self, location: str) -> str:
        """Async get weather using MCP."""
        try:
            # Parse location
            if ',' in location:
                city, country = [part.strip() for part in location.split(',', 1)]
            else:
                city = location.strip()
                country = ""

            # Find the weather tool
            weather_tool = next((tool for tool in self.tools if 'weather' in tool.name.lower()), None)
            if not weather_tool:
                return "❌ Weather tool not found on server"

            # Call the tool
            params = {"city": city, "country": country}
            result = await self.session.call_tool(weather_tool.name, params)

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
                return "❌ No content received from server"

            try:
                # Try to parse as JSON
                parsed = json.loads(content_text)
                if isinstance(parsed, dict):
                    if 'error' in parsed:
                        return f"❌ Error: {parsed['error']}"

                    # Format weather data nicely
                    if 'current_weather' in parsed:
                        weather = parsed['current_weather']
                        formatted = f"🌍 **{parsed.get('location', location)}**\n\n"
                        formatted += f"🌡️ Temperature: {weather.get('temperature_celsius', 'N/A')}°C\n"
                        formatted += f"🌤️ Conditions: {weather.get('weather_description', 'N/A')}\n"
                        formatted += f"💨 Wind: {weather.get('wind_speed_kmh', 'N/A')} km/h\n"
                        formatted += f"💧 Humidity: {weather.get('humidity_percent', 'N/A')}%\n"
                        formatted += f"\n⏰ Last updated: {time.strftime('%H:%M')}\n⚡ **Powered by MCP**"
                        return formatted
                    elif 'temperature (°C)' in parsed:
                        # Handle the original format from your server
                        formatted = f"🌍 **{parsed.get('location', location)}**\n\n"
                        formatted += f"🌡️ Temperature: {parsed.get('temperature (°C)', 'N/A')}°C\n"
                        formatted += f"🌤️ Weather Code: {parsed.get('weather_code', 'N/A')}\n"
                        formatted += f"🕐 Timezone: {parsed.get('timezone', 'N/A')}\n"
                        formatted += f"🕒 Local Time: {parsed.get('local_time', 'N/A')}\n"
                        formatted += f"\n⏰ Last updated: {time.strftime('%H:%M')}\n⚡ **Powered by MCP**"
                        return formatted
                    else:
                        return f"🌍 **Weather for {location}**\n\n✅ Weather data:\n```json\n{json.dumps(parsed, indent=2)}\n```\n\n⚡ **Powered by MCP**"

            except json.JSONDecodeError:
                # If not JSON, return as text
                return f"🌍 **Weather for {location}**\n\n✅ Weather data:\n```\n{content_text}\n```\n\n⚡ **Powered by MCP**"

            return f"🌍 **Weather for {location}**\n\n✅ Raw result:\n{content_text}\n\n⚡ **Powered by MCP**"

        except Exception as e:
            return f"❌ Failed to get weather: {str(e)}"
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle Weather Oracle commands."""
        parts = command.strip().split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == "weather" and len(parts) > 1:
            return self.get_weather(parts[1])
        elif cmd == "connect":
            return self.connect_to_mcp()
        elif cmd == "status":
            status = "🟢 Connected" if self.connected else "🔴 Disconnected"
            return f"🌤️ **Weather Oracle Status**\n\nConnection: {status}\nLast update: {time.strftime('%H:%M')}"
        elif cmd == "help":
            return """🌤️ **Weather Oracle Commands:**

**weather** `location` - Get weather (e.g., 'weather Berlin, Germany')
**connect** - Connect to MCP weather server
**status** - Check connection status
**help** - Show this help

🌍 **Example Commands:**
• weather London, UK
• weather Tokyo
• weather New York, USA

⚡ **Powered by MCP (Model Context Protocol)**"""
        else:
            return "❓ Invalid command. Try: `weather <location>`, `connect`, `status`, or `help`"


# Global Weather Oracle service instance
weather_oracle_service = WeatherOracleService()


def auto_register(game_engine):
    """Auto-register the Weather Oracle addon with the game engine.
    
    This function makes the addon self-contained by handling its own registration.
    """
    try:
        # Create the weather oracle NPC definition
        weather_oracle_npc = {
            'id': 'weather_oracle_auto',
            'name': '🌤️ Weather Oracle (MCCP)',
            'x': 200, 'y': 350,
            'char': '🌤️',
            'type': 'mcp',
            'personality': 'weather_oracle',
            'description': 'Self-contained MCP-powered weather information service'
        }
        
        # Register the NPC with the NPC service
        npc_service = game_engine.get_npc_service()
        npc_service.register_npc('weather_oracle_auto', weather_oracle_npc)
        
        # Register the addon for handling private message commands
        world = game_engine.get_world()
        if not hasattr(world, 'addon_npcs'):
            world.addon_npcs = {}
        world.addon_npcs['weather_oracle_auto'] = weather_oracle_service
        
        print("[WeatherOracleAddon] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[WeatherOracleAddon] Error during auto-registration: {e}")
        return False
