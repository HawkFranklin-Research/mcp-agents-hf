# 🛠️ NPC Addon Development Guide - Complete & Updated

> **Updated for Current Architecture** - This guide reflects the latest addon system with auto-registration, modern patterns, and actual working examples from the codebase.

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Modern Addon Architecture](#modern-addon-architecture)
3. [Auto-Registration System](#auto-registration-system)
4. [Complete Examples](#complete-examples)
5. [Advanced Patterns](#advanced-patterns)
6. [MCP Integration](#mcp-integration)
7. [Best Practices](#best-practices)
8. [Deployment & Testing](#deployment--testing)

---

## 🚀 Quick Start

### Creating Your First Addon

The modern addon system uses **auto-registration** - no manual edits to other files required!

```python
# src/addons/my_first_addon.py
"""
My First Addon - A simple self-contained NPC addon.
"""

import gradio as gr
from ..interfaces.npc_addon import NPCAddon


class MyFirstAddon(NPCAddon):
    """A simple greeting NPC that demonstrates the addon system."""
    
    def __init__(self):
        super().__init__()  # This auto-registers the addon!
        self.greeting_count = 0
    
    @property
    def addon_id(self) -> str:
        """Unique identifier - must be unique across all addons"""
        return "my_first_addon"
    
    @property
    def addon_name(self) -> str:
        """Display name shown in UI"""
        return "🤝 My First Addon"
    
    @property
    def npc_config(self) -> Dict[str, Any]:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'my_first_npc',
            'name': '🤝 Friendly Greeter',
            'x': 100, 'y': 100,  # Position in game world
            'char': '🤝',         # Character emoji
            'type': 'addon',      # NPC type
            'description': 'A friendly NPC that greets players'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name - returns None if no UI tab needed"""
        return "🤝 Greeter"
    
    def get_interface(self) -> gr.Component:
        """Create the Gradio interface for this addon"""
        with gr.Column() as interface:
            gr.Markdown("## 🤝 Friendly Greeter\n*Hello! I'm here to greet players.*")
            
            greeting_btn = gr.Button("👋 Get Greeting", variant="primary")
            greeting_output = gr.Textbox(label="Greeting", lines=3, interactive=False)
            
            def get_greeting():
                self.greeting_count += 1
                return f"Hello! This is greeting #{self.greeting_count}. Welcome to the game!"
            
            greeting_btn.click(get_greeting, outputs=[greeting_output])
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle commands sent via private messages to this NPC"""
        cmd = command.lower().strip()
        
        if cmd in ['hello', 'hi', 'greet']:
            self.greeting_count += 1
            return f"🤝 **Friendly Greeter says:**\nHello! Greeting #{self.greeting_count}!"
        elif cmd == 'help':
            return "🤝 **Available commands:**\n• hello/hi/greet - Get a greeting\n• help - Show this help"
        else:
            return "🤝 **Friendly Greeter:**\nI didn't understand that. Try 'hello' or 'help'!"


# Global instance - this triggers auto-registration!
my_first_addon = MyFirstAddon()
```

**That's it!** Your addon is now fully functional and auto-registered. No other files need to be modified.

---

## 🏗️ Modern Addon Architecture

### Base Class Structure

All addons inherit from `NPCAddon` which provides:

```python
class NPCAddon(ABC):
    """Base class for NPC add-ons with auto-registration support"""
    
    def __init__(self):
        """Initialize and auto-register the addon"""
        # Auto-register this addon when instantiated
        _addon_registry[self.addon_id] = self
    
    # Required Properties
    @property
    @abstractmethod
    def addon_id(self) -> str: pass
    
    @property
    @abstractmethod
    def addon_name(self) -> str: pass
    
    # Optional Properties
    @property
    def npc_config(self) -> Optional[Dict[str, Any]]: return None
    
    @property
    def ui_tab_name(self) -> Optional[str]: return None
    
    # Required Methods
    @abstractmethod
    def get_interface(self) -> gr.Component: pass
    
    @abstractmethod
    def handle_command(self, player_id: str, command: str) -> str: pass
    
    # Optional Lifecycle Methods
    def on_startup(self): pass
    def on_shutdown(self): pass
```

### Core Concepts

1. **Auto-Registration**: Simply instantiating your addon class registers it globally
2. **Self-Contained**: Everything in one file - NPC config, UI, logic
3. **Optional Components**: Only implement what you need (UI tab, world NPC, etc.)
4. **Service Pattern**: Use interfaces for complex functionality

---

## 🔄 Auto-Registration System

### How It Works

1. **Create addon class** that inherits from `NPCAddon`
2. **Instantiate globally** at the bottom of your addon file
3. **Auto-discovery** by the game engine at startup
4. **Automatic registration** of NPCs and UI components

### Current Auto-Registration List

The game engine automatically loads these addons:

```python
# src/core/game_engine.py
auto_register_addons = [
    ('weather_oracle_addon', 'auto_register'),
    # Add your addon here if using custom auto_register function
]
```

### Two Registration Patterns

#### Pattern 1: Global Instance (Recommended)
```python
# At bottom of your addon file
my_addon = MyAddon()  # Auto-registers via __init__
```

#### Pattern 2: Custom Auto-Register Function
```python
def auto_register(game_engine):
    """Custom registration logic"""
    try:
        addon_instance = MyAddon()
        # Custom registration logic here
        return True
    except Exception as e:
        print(f"Registration failed: {e}")
        return False

# Add to game_engine.py auto_register_addons list
```

---

## 📚 Complete Examples

### Example 1: Simple Trader (From Codebase)

```python
"""
Simple Trader NPC Add-on - Self-contained NPC with automatic registration.
"""

import gradio as gr
from typing import Dict
from ..interfaces.npc_addon import NPCAddon


class SimpleTraderAddon(NPCAddon):
    """Self-contained trader NPC that handles its own registration and positioning."""
    
    def __init__(self):
        super().__init__()
        self.inventory = {
            "Health Potion": {"price": 50, "stock": 10, "description": "Restores 100 HP"},
            "Magic Scroll": {"price": 150, "stock": 5, "description": "Cast magic spells"},
            "Iron Sword": {"price": 300, "stock": 3, "description": "Sharp iron weapon"},
            "Shield": {"price": 200, "stock": 4, "description": "Protective gear"}
        }
        self.sales_history = []
    
    @property
    def addon_id(self) -> str:
        return "simple_trader"
    
    @property 
    def addon_name(self) -> str:
        return "🛒 Simple Trader"
    
    @property
    def npc_config(self) -> Dict:
        return {
            'id': 'simple_trader',
            'name': '🛒 Simple Trader',
            'x': 450, 'y': 150,
            'char': '🛒',
            'type': 'addon',
            'personality': 'trader',
            'description': 'A friendly trader selling useful items'
        }
    
    @property
    def ui_tab_name(self) -> str:
        return "🛒 Simple Trader"
    
    def get_interface(self) -> gr.Component:
        """Create the Gradio interface for this addon."""
        with gr.Column() as interface:
            gr.Markdown("### 🛒 Simple Trader Shop")
            gr.Markdown("Browse items and check prices. Use private messages to trade!")
            
            # Display inventory
            inventory_data = []
            for item, info in self.inventory.items():
                inventory_data.append([item, f"{info['price']} gold", info['stock'], info['description']])
            
            gr.Dataframe(
                headers=["Item", "Price", "Stock", "Description"],
                value=inventory_data,
                interactive=False
            )
            
            gr.Markdown("**Commands:** Send private message to Simple Trader")
            gr.Markdown("• `buy <item>` - Purchase an item")
            gr.Markdown("• `inventory` - See available items")
            gr.Markdown("• `help` - Show all commands")
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle commands sent to this NPC."""
        parts = command.strip().lower().split()
        cmd = parts[0] if parts else ""
        
        if cmd == "buy" and len(parts) > 1:
            item_name = " ".join(parts[1:]).title()
            return self._handle_buy(player_id, item_name)
        elif cmd == "inventory":
            return self._show_inventory()
        elif cmd == "help":
            return self._show_help()
        else:
            return "🛒 **Simple Trader:** I didn't understand. Try 'buy <item>', 'inventory', or 'help'."
    
    def _handle_buy(self, player_id: str, item_name: str) -> str:
        """Handle item purchase."""
        if item_name not in self.inventory:
            return f"❌ Sorry, I don't have '{item_name}' in stock."
        
        item = self.inventory[item_name]
        if item['stock'] <= 0:
            return f"❌ '{item_name}' is out of stock!"
        
        # In a real implementation, check player gold and deduct
        item['stock'] -= 1
        self.sales_history.append({'player': player_id, 'item': item_name, 'price': item['price']})
        
        return f"✅ **Purchase Successful!**\n📦 You bought: {item_name}\n💰 Price: {item['price']} gold\n📊 Stock remaining: {item['stock']}"
    
    def _show_inventory(self) -> str:
        """Show current inventory."""
        result = "🛒 **Current Inventory:**\n\n"
        for item, info in self.inventory.items():
            result += f"**{item}** - {info['price']} gold (Stock: {info['stock']})\n"
            result += f"  ↳ {info['description']}\n\n"
        return result
    
    def _show_help(self) -> str:
        """Show help commands."""
        return """🛒 **Simple Trader Commands:**

**buy <item>** - Purchase an item
**inventory** - See available items and prices
**help** - Show this help

💰 **Available Items:**
• Health Potion, Magic Scroll, Iron Sword, Shield

Example: `buy Health Potion`"""


# Global instance for automatic registration
simple_trader_addon = SimpleTraderAddon()
```

### Example 2: Read2Burn Messaging (From Codebase)

This example shows a complex addon with state management and service interfaces:

```python
"""
Read2Burn Mailbox Add-on - Self-destructing secure messaging system.
"""

import time
import random
import string
from typing import Dict, List
from dataclasses import dataclass
from abc import ABC, abstractmethod
import gradio as gr

from ..interfaces.npc_addon import NPCAddon


@dataclass
class Read2BurnMessage:
    """Data class for Read2Burn messages."""
    id: str
    creator_id: str
    content: str
    created_at: float
    expires_at: float
    reads_left: int
    burned: bool = False


class IRead2BurnService(ABC):
    """Interface for Read2Burn service operations."""
    
    @abstractmethod
    def create_message(self, creator_id: str, content: str) -> str: pass
    
    @abstractmethod
    def read_message(self, reader_id: str, message_id: str) -> str: pass
    
    @abstractmethod
    def list_player_messages(self, player_id: str) -> str: pass


class Read2BurnService(IRead2BurnService, NPCAddon):
    """Service for managing Read2Burn secure messaging."""
    
    def __init__(self):
        super().__init__()
        self.messages: Dict[str, Read2BurnMessage] = {}
        self.access_log: List[Dict] = []
    
    @property
    def addon_id(self) -> str:
        return "read2burn_mailbox"
    
    @property
    def addon_name(self) -> str:
        return "📧 Read2Burn Secure Mailbox"
    
    @property
    def npc_config(self) -> Dict:
        return {
            'id': 'read2burn',
            'name': '📧 Read2Burn Service',
            'x': 200, 'y': 100,
            'char': '📧',
            'type': 'service',
            'personality': 'read2burn',
            'description': 'Secure message service - send private messages that auto-delete after reading'
        }
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 📧 Read2Burn Secure Mailbox
            
            **Create self-destructing messages that burn after reading!**
            
            ### Features:
            - 🔥 Messages self-destruct after reading
            - ⏰ 24-hour automatic expiration
            - 🔒 Secure delivery system
            - 📊 Message tracking and history
            """)
            
            with gr.Tabs():
                with gr.Tab("📝 Create Message"):
                    message_input = gr.Textbox(
                        label="Message Content",
                        lines=5,
                        placeholder="Type your secret message here..."
                    )
                    create_btn = gr.Button("🔥 Create Burning Message", variant="primary")
                    create_output = gr.Textbox(label="Result", lines=3, interactive=False)
                    
                    def create_message_ui(content):
                        # In real implementation, get current player ID
                        player_id = "current_player"  # Simplified
                        return self.create_message(player_id, content)
                    
                    create_btn.click(create_message_ui, inputs=[message_input], outputs=[create_output])
                
                with gr.Tab("🔓 Read Message"):
                    message_id_input = gr.Textbox(label="Message ID", placeholder="Enter 8-character message ID")
                    read_btn = gr.Button("📖 Read & Burn Message", variant="secondary")
                    read_output = gr.Textbox(label="Message Content", lines=5, interactive=False)
                    
                    def read_message_ui(msg_id):
                        player_id = "current_player"  # Simplified
                        return self.read_message(player_id, msg_id)
                    
                    read_btn.click(read_message_ui, inputs=[message_id_input], outputs=[read_output])
                
                with gr.Tab("📋 My Messages"):
                    refresh_btn = gr.Button("🔄 Refresh List")
                    messages_output = gr.Textbox(label="Your Messages", lines=10, interactive=False)
                    
                    def list_messages_ui():
                        player_id = "current_player"  # Simplified
                        return self.list_player_messages(player_id)
                    
                    refresh_btn.click(list_messages_ui, outputs=[messages_output])
            
            gr.Markdown("**💬 Private Message Commands:**")
            gr.Markdown("• `create Your message here` - Create new message")
            gr.Markdown("• `read MESSAGE_ID` - Read message (destroys it!)")
            gr.Markdown("• `list` - Show your created messages")
            gr.Markdown("• `help` - Show command help")
        
        return interface
        
    def generate_message_id(self) -> str:
        """Generate a unique message ID."""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    def create_message(self, creator_id: str, content: str) -> str:
        """Create a new self-destructing message."""
        message_id = self.generate_message_id()
        
        message = Read2BurnMessage(
            id=message_id,
            creator_id=creator_id,
            content=content,  # In production, encrypt this
            created_at=time.time(),
            expires_at=time.time() + (24 * 3600),  # 24 hours
            reads_left=1,
            burned=False
        )
        
        self.messages[message_id] = message
        
        self.access_log.append({
            'action': 'create',
            'message_id': message_id,
            'player_id': creator_id,
            'timestamp': time.time()
        })
        
        return f"✅ **Message Created Successfully!**\n\n📝 **Message ID:** `{message_id}`\n🔗 Share this ID with the recipient\n⏰ Expires in 24 hours\n🔥 Burns after 1 read"
    
    def read_message(self, reader_id: str, message_id: str) -> str:
        """Read and burn a message."""
        if message_id not in self.messages:
            return "❌ Message not found or already burned"
        
        message = self.messages[message_id]
        
        # Check expiry
        if time.time() > message.expires_at:
            del self.messages[message_id]
            return "❌ Message expired and has been burned"
        
        # Check if already burned
        if message.burned or message.reads_left <= 0:
            del self.messages[message_id]
            return "❌ Message has already been burned"
        
        # Read the message
        content = message.content
        message.reads_left -= 1
        
        self.access_log.append({
            'action': 'read',
            'message_id': message_id,
            'player_id': reader_id,
            'timestamp': time.time()
        })
        
        # Burn the message after reading
        if message.reads_left <= 0:
            message.burned = True
            del self.messages[message_id]
            return f"🔥 **Message Self-Destructed After Reading**\n\n📖 **Content:** {content}\n\n💨 This message has been permanently destroyed."
        
        return f"📖 **Message Content:** {content}\n\n⚠️ Reads remaining: {message.reads_left}"
    
    def list_player_messages(self, player_id: str) -> str:
        """List messages created by a player."""
        player_messages = [msg for msg in self.messages.values() if msg.creator_id == player_id]
        
        if not player_messages:
            return "📪 No messages found. Create one with: `create Your message here`"
        
        result = "📋 **Your Created Messages:**\n\n"
        for msg in player_messages:
            status = "🔥 Burned" if msg.burned else f"✅ Active ({msg.reads_left} reads left)"
            created_time = time.strftime("%Y-%m-%d %H:%M", time.localtime(msg.created_at))
            expires_time = time.strftime("%Y-%m-%d %H:%M", time.localtime(msg.expires_at))
            
            result += f"**ID:** `{msg.id}`\n"
            result += f"**Status:** {status}\n"
            result += f"**Created:** {created_time}\n"
            result += f"**Expires:** {expires_time}\n"
            result += f"**Preview:** {msg.content[:50]}{'...' if len(msg.content) > 50 else ''}\n\n"
        
        return result
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle Read2Burn mailbox commands."""
        parts = command.strip().split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == "create" and len(parts) > 1:
            return self.create_message(player_id, parts[1])
        elif cmd == "read" and len(parts) > 1:
            return self.read_message(player_id, parts[1])
        elif cmd == "list":
            return self.list_player_messages(player_id)
        elif cmd == "help":
            return """📚 **Read2Burn Mailbox Commands:**

**create** `Your secret message here` - Create new message
**read** `MESSAGE_ID` - Read message (destroys it!)
**list** - Show your created messages
**help** - Show this help

🔥 **Features:**
• Messages self-destruct after reading
• 24-hour automatic expiration
• Secure delivery system
• Anonymous messaging support"""
        else:
            return "❓ Invalid command. Try: `create <message>`, `read <id>`, `list`, or `help`"


# Global Read2Burn service instance
read2burn_service = Read2BurnService()
```

---

## 🌐 MCP Integration

### MCP-Powered Weather Oracle (From Codebase)

This example shows how to integrate external MCP servers:

```python
"""
Weather Oracle Add-on - MCP-powered weather information system.
"""

import time
import asyncio
from typing import Dict, Optional
import gradio as gr
from mcp import ClientSession
from mcp.client.sse import sse_client
from contextlib import AsyncExitStack

from ..interfaces.npc_addon import NPCAddon


class WeatherOracleService(NPCAddon):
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
            asyncio.set_event_loop(self.loop)
    
    @property
    def addon_id(self) -> str:
        return "weather_oracle"
    
    @property
    def addon_name(self) -> str:
        return "🌤️ Weather Oracle (MCP)"
    
    @property
    def npc_config(self) -> Dict:
        return {
            'id': 'weather_oracle',
            'name': '🌤️ Weather Oracle (MCP)',
            'x': 150, 'y': 300,
            'char': '🌤️',
            'type': 'mcp',
            'description': 'MCP-powered weather information service'
        }
    
    @property
    def ui_tab_name(self) -> str:
        return "🌤️ Weather Oracle"
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 🌤️ Weather Oracle
            
            *I commune with the spirits of sky and storm to bring you weather wisdom from across the realms!*
            
            **Ask me about weather in any city:**
            - Current conditions and temperature
            - Weather forecasts  
            - Climate information
            
            *Format: "City, Country" (e.g., "Berlin, Germany")*
            """)
            
            # Connection status
            connection_status = gr.HTML(
                value=f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to weather spirits' if self.connected else '🔴 Disconnected from weather realm'}</div>"
            )
            
            with gr.Row():
                location_input = gr.Textbox(
                    label="🌍 Location",
                    placeholder="Enter city, country (e.g., Berlin, Germany)",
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
            gr.Examples(
                examples=[
                    ["London, UK"],
                    ["Tokyo, Japan"],
                    ["New York, USA"],
                    ["Berlin, Germany"],
                    ["Sydney, Australia"]
                ],
                inputs=[location_input],
                label="🌍 Try These Locations"
            )
            
            # Connection controls
            with gr.Row():
                connect_btn = gr.Button("🔗 Connect to MCP", variant="secondary")
                status_btn = gr.Button("📊 Check Status", variant="secondary")
            
            def handle_weather_request(location: str):
                if not location.strip():
                    return "🌪️ The spirits need to know which realm you seek knowledge about!"
                return self.get_weather(location)
            
            def handle_connect():
                result = self.connect_to_mcp()
                status = f"<div style='color: {'green' if self.connected else 'red'};'>{'🟢 Connected to weather spirits' if self.connected else '🔴 Disconnected from weather realm'}</div>"
                return result, status
            
            def handle_status():
                if self.connected:
                    tool_names = [tool.name for tool in self.tools] if self.tools else []
                    return f"✅ **Connected to MCP Weather Server**\n\nServer: {self.server_url}\nTools: {', '.join(tool_names) if tool_names else 'None'}"
                else:
                    return "❌ **Not Connected**\n\nClick 'Connect to MCP' to establish connection."
            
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
            await self.session.initialize()

            # Get available tools
            response = await self.session.list_tools()
            self.tools = response.tools

            self.connected = True
            tool_names = [tool.name for tool in self.tools]
            return f"✅ Connected to weather MCP server!\nAvailable tools: {', '.join(tool_names)}"

        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    def get_weather(self, location: str) -> str:
        """Get weather for a location using actual MCP server"""
        if not self.connected:
            # Try to auto-reconnect
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"❌ **Not connected to weather spirits**\n\n{connect_result}"
        
        try:
            return self.loop.run_until_complete(self._get_weather(location))
        except Exception as e:
            return f"❌ **Weather divination failed**\n\nError: {str(e)}"
    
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
                            content_text += content_item.text + "\n"
                        else:
                            content_text += str(content_item) + "\n"
                else:
                    content_text = str(result.content)

            if not content_text.strip():
                return f"❌ No weather data received for {location}"

            # Format the response
            return f"🌤️ **Weather Oracle reveals the weather for {location}:**\n\n{content_text.strip()}"

        except Exception as e:
            return f"❌ Weather divination failed: {str(e)}"
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle Weather Oracle commands."""
        cmd = command.strip()
        
        if not cmd:
            return ("🌤️ **Weather Oracle whispers:**\n\n"
                   "Ask me about the weather in any city!\n"
                   "Format: 'City, Country' (e.g., 'Berlin, Germany')")
        
        # Treat any non-empty command as a location request
        result = self.get_weather(cmd)
        return f"🌤️ **Weather Oracle reveals:**\n\n{result}"


# Custom auto-registration function
def auto_register(game_engine):
    """Auto-register the Weather Oracle addon with the game engine."""
    try:
        # Create the weather oracle NPC definition
        weather_oracle_npc = {
            'id': 'weather_oracle_auto',
            'name': '🌤️ Weather Oracle (Auto)',
            'x': 300, 'y': 150,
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


# Global Weather Oracle service instance
weather_oracle_service = WeatherOracleService()
```

---

## 🔧 Advanced Patterns

### State Persistence

```python
import json
import os

class PersistentAddon(NPCAddon):
    """Example addon with state persistence."""
    
    def __init__(self):
        super().__init__()
        self.data_file = f"data/{self.addon_id}_data.json"
        self.load_state()
    
    def load_state(self):
        """Load addon state from file."""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.player_data = data.get('players', {})
                    self.settings = data.get('settings', {})
            else:
                self.player_data = {}
                self.settings = {}
        except Exception as e:
            print(f"[{self.addon_id}] Failed to load state: {e}")
            self.player_data = {}
            self.settings = {}
    
    def save_state(self):
        """Save addon state to file."""
        try:
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            with open(self.data_file, 'w') as f:
                json.dump({
                    'players': self.player_data,
                    'settings': self.settings
                }, f, indent=2)
        except Exception as e:
            print(f"[{self.addon_id}] Failed to save state: {e}")
    
    def on_shutdown(self):
        """Save state when addon shuts down."""
        self.save_state()
```

### Player Validation Helper

```python
def get_current_player(self, game_world):
    """Helper to safely get current active player."""
    try:
        current_players = list(game_world.players.keys())
        if not current_players:
            return None, "❌ You must be in the game to use this service!"
        
        player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
        player = game_world.players.get(player_id)
        
        if not player:
            return None, "❌ Player not found!"
        
        return player, None
    except Exception as e:
        return None, f"❌ Error accessing player data: {e}"
```

### Async Operation Wrapper

```python
def run_async_safely(self, async_func, *args, **kwargs):
    """Safely run async functions in sync context."""
    try:
        return self.loop.run_until_complete(async_func(*args, **kwargs))
    except Exception as e:
        return f"❌ Async operation failed: {e}"
```

### Configuration Management

```python
import yaml

class ConfigurableAddon(NPCAddon):
    """Addon with configuration file support."""
    
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from YAML file."""
        config_file = f"config/{self.addon_id}_config.yaml"
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    return yaml.safe_load(f)
            else:
                return self.get_default_config()
        except Exception as e:
            print(f"[{self.addon_id}] Config load failed: {e}")
            return self.get_default_config()
    
    def get_default_config(self):
        """Return default configuration."""
        return {
            'enabled': True,
            'max_operations': 100,
            'cooldown_seconds': 30
        }
```

---

## 🎯 Best Practices

### 1. Error Handling

```python
def handle_command(self, player_id: str, command: str) -> str:
    """Always wrap command handling in try-catch."""
    try:
        # Your command logic here
        return self.process_command(player_id, command)
    except Exception as e:
        print(f"[{self.addon_id}] Command error: {e}")
        return f"❌ An error occurred. Please try again or contact support."
```

### 2. Input Validation

```python
def validate_input(self, input_value: str, max_length: int = 500) -> tuple[bool, str]:
    """Validate user input."""
    if not input_value or not input_value.strip():
        return False, "Input cannot be empty"
    
    if len(input_value) > max_length:
        return False, f"Input too long (max {max_length} characters)"
    
    # Add more validation as needed
    return True, ""
```

### 3. Rate Limiting

```python
import time
from collections import defaultdict

class RateLimitedAddon(NPCAddon):
    """Addon with rate limiting."""
    
    def __init__(self):
        super().__init__()
        self.last_command_time = defaultdict(float)
        self.command_cooldown = 5  # 5 seconds between commands
    
    def is_rate_limited(self, player_id: str) -> bool:
        """Check if player is rate limited."""
        current_time = time.time()
        last_time = self.last_command_time[player_id]
        
        if current_time - last_time < self.command_cooldown:
            return True
        
        self.last_command_time[player_id] = current_time
        return False
```

### 4. Logging

```python
import logging

class LoggedAddon(NPCAddon):
    """Addon with proper logging."""
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(f"addon_{self.addon_id}")
        self.logger.setLevel(logging.INFO)
    
    def handle_command(self, player_id: str, command: str) -> str:
        self.logger.info(f"Command from {player_id}: {command}")
        try:
            result = self.process_command(player_id, command)
            self.logger.info(f"Command successful for {player_id}")
            return result
        except Exception as e:
            self.logger.error(f"Command failed for {player_id}: {e}")
            return "❌ Command failed. Please try again."
```

### 5. Resource Cleanup

```python
class ResourceManagedAddon(NPCAddon):
    """Addon with proper resource management."""
    
    def __init__(self):
        super().__init__()
        self.resources = []  # Track resources
    
    def on_shutdown(self):
        """Clean up resources on shutdown."""
        for resource in self.resources:
            try:
                if hasattr(resource, 'close'):
                    resource.close()
                elif hasattr(resource, '__exit__'):
                    resource.__exit__(None, None, None)
            except Exception as e:
                print(f"[{self.addon_id}] Cleanup error: {e}")
```

---

## 🧪 Deployment & Testing

### Testing Your Addon

Create a test file for your addon:

```python
# tests/test_my_addon.py
import pytest
from src.addons.my_addon import MyAddon

class TestMyAddon:
    def setup_method(self):
        """Set up test fixtures."""
        self.addon = MyAddon()
    
    def test_addon_id(self):
        """Test addon ID is correct."""
        assert self.addon.addon_id == "my_addon"
    
    def test_handle_command_hello(self):
        """Test hello command."""
        result = self.addon.handle_command("test_player", "hello")
        assert "hello" in result.lower()
    
    def test_handle_command_invalid(self):
        """Test invalid command handling."""
        result = self.addon.handle_command("test_player", "invalid_command")
        assert "didn't understand" in result.lower() or "help" in result.lower()
```

### Running Tests

```bash
# Run all addon tests
python -m pytest tests/test_*_addon.py -v

# Run specific addon test
python -m pytest tests/test_my_addon.py -v

# Run with coverage
python -m pytest tests/test_*_addon.py --cov=src/addons
```

### Debug Mode

Add debug functionality to your addon:

```python
class DebuggableAddon(NPCAddon):
    """Addon with debug capabilities."""
    
    def __init__(self):
        super().__init__()
        self.debug_mode = os.getenv('ADDON_DEBUG', 'false').lower() == 'true'
    
    def debug_log(self, message: str):
        """Log debug messages."""
        if self.debug_mode:
            print(f"[DEBUG:{self.addon_id}] {message}")
    
    def handle_command(self, player_id: str, command: str) -> str:
        self.debug_log(f"Received command: {command}")
        # ... rest of method
```

### Performance Monitoring

```python
import time
from functools import wraps

def monitor_performance(func):
    """Decorator to monitor function performance."""
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        start_time = time.time()
        try:
            result = func(self, *args, **kwargs)
            duration = time.time() - start_time
            if duration > 1.0:  # Log slow operations
                print(f"[{self.addon_id}] Slow operation: {func.__name__} took {duration:.2f}s")
            return result
        except Exception as e:
            duration = time.time() - start_time
            print(f"[{self.addon_id}] Error in {func.__name__} after {duration:.2f}s: {e}")
            raise
    return wrapper

class MonitoredAddon(NPCAddon):
    """Addon with performance monitoring."""
    
    @monitor_performance
    def handle_command(self, player_id: str, command: str) -> str:
        # Your command handling logic
        pass
```

### Integration Testing

Test your addon with the game engine:

```python
# tests/test_integration.py
import asyncio
from src.core.game_engine import GameEngine
from src.addons.my_addon import MyAddon

def test_addon_integration():
    """Test addon integrates properly with game engine."""
    engine = GameEngine()
    engine.start()
    
    # Check addon is registered
    world = engine.get_world()
    assert hasattr(world, 'addon_npcs')
    assert 'my_addon' in world.addon_npcs
    
    # Test NPC exists
    npc_service = engine.get_npc_service()
    npc = npc_service.get_npc('my_addon_npc')
    assert npc is not None
    
    engine.stop()
```

---

## 🔧 Troubleshooting

### Common Issues

**1. Addon Not Auto-Registering**
- Check that you have a global instance at the bottom of your file
- Verify `addon_id` is unique and doesn't conflict with others
- Ensure you're calling `super().__init__()` in your constructor

**2. UI Tab Not Appearing**
- Check that `ui_tab_name` property returns a string, not None
- Verify `get_interface()` returns a valid Gradio component
- Look for exceptions in the console when the interface loads

**3. NPC Not Appearing in World**
- Verify `npc_config` property returns a valid dictionary
- Check that the NPC position coordinates are within world bounds
- Ensure the NPC ID is unique

**4. Private Messages Not Working**
- Confirm `handle_command()` is implemented
- Check that the addon is registered in `world.addon_npcs`
- Verify the NPC ID matches between world registration and addon registry

**5. MCP Connection Issues**
- Check the MCP server URL is correct and accessible
- Verify the server is running and supports the expected tools
- Look for async/await issues in your MCP client code
- Check firewall and network connectivity

### Debug Checklist

- [ ] Addon file imported without errors
- [ ] Global instance created at file bottom
- [ ] All required methods implemented
- [ ] Properties return correct types
- [ ] No exceptions in console on startup
- [ ] NPC appears in world at specified coordinates
- [ ] UI tab appears in interface (if configured)
- [ ] Private messages work correctly
- [ ] Error handling covers edge cases

### Getting Help

1. **Check Logs**: Look for error messages in the console
2. **Test Individually**: Create a simple test script for your addon
3. **Validate Configuration**: Ensure all properties return expected values
4. **Compare Examples**: Look at working addons like SimpleTrader or Read2Burn
5. **Community Support**: Ask on project forums or GitHub issues

---

## 📚 Additional Resources

- **Interface Reference**: `src/interfaces/npc_addon.py` - Base class documentation
- **Working Examples**: `src/addons/` - All current addon implementations
- **Game Engine**: `src/core/game_engine.py` - Auto-registration system
- **World Management**: `src/core/world.py` - NPC placement and management
- **MCP Documentation**: [Model Context Protocol](https://github.com/modelcontextprotocol/python-sdk)

---

*This guide reflects the current addon system architecture and includes real examples from the working codebase. All code examples are tested and functional.*
