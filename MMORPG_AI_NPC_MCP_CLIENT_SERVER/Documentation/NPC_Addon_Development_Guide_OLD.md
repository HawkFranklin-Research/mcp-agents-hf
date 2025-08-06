# Building NPC Add-ons for MMORPG Game

This comprehensive guide shows you how to create custom NPC add-ons for the MMORPG game, with examples ranging from simple text-based NPCs to complex MCP-powered services.

## Table of Contents

1. [Basic NPC Add-on Structure](#basic-npc-add-on-structure)
2. [Creating a Simple Add-on](#creating-a-simple-add-on)
3. [Advanced Add-on with State Management](#advanced-add-on-with-state-management)
4. [MCP-Powered Add-on](#mcp-powered-add-on)
5. [Integration into the Game](#integration-into-the-game)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)

---

## Basic NPC Add-on Structure

Every NPC add-on must inherit from the `NPCAddon` abstract base class and implement four required methods:

```python
from abc import ABC, abstractmethod
import gradio as gr

class NPCAddon(ABC):
    """Base class for NPC add-ons"""
    
    @property
    @abstractmethod
    def addon_id(self) -> str:
        """Unique identifier for this add-on"""
        pass
    
    @property
    @abstractmethod
    def addon_name(self) -> str:
        """Display name for this add-on"""
        pass
    
    @abstractmethod
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        pass
    
    @abstractmethod
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle player commands via private messages"""
        pass
```

### Key Requirements

1. **Unique ID**: Each add-on needs a unique `addon_id`
2. **Display Name**: User-friendly name shown in the interface
3. **Gradio Interface**: Web interface for players to interact with
4. **Command Handler**: Process commands sent via private messages to the NPC

---

## Creating a Simple Add-on

Let's create a **Fortune Teller** NPC that gives random predictions:

```python
import random
import time
from typing import Dict, List

class FortuneTellerAddon(NPCAddon):
    """Fortune Teller NPC - gives random predictions and wisdom"""
    
    def __init__(self):
        self.fortunes = [
            "A great adventure awaits you beyond the eastern mountains!",
            "Beware of strangers bearing gifts in the next full moon.",
            "Your courage will be tested, but victory will be yours.",
            "Gold will come to you through an unexpected friendship.",
            "The stars suggest a powerful ally will join your quest.",
            "A hidden treasure lies where the old oak meets the stream.",
            "Your wisdom will grow through helping others in need.",
            "Trust your instincts - they will guide you true.",
            "A challenge approaches, but it will make you stronger.",
            "The path you seek becomes clear under starlight."
        ]
        
        self.player_fortunes: Dict[str, Dict] = {}  # Track player fortune history
    
    @property
    def addon_id(self) -> str:
        return "fortune_teller"
    
    @property
    def addon_name(self) -> str:
        return "🔮 Mystic Fortune Teller"
    
    def get_interface(self) -> gr.Component:
        """Create the Gradio interface for fortune telling"""
        with gr.Column() as interface:
            gr.Markdown("""
            ## 🔮 Mystic Fortune Teller
            
            *Peer into the mists of time and discover your destiny...*
            
            **Services Available:**
            - 🌟 **Daily Fortune** - Receive guidance for your journey
            - 📜 **Fortune History** - View your past predictions
            - 🎲 **Lucky Numbers** - Get your lucky numbers for today
            """)
            
            with gr.Row():
                fortune_btn = gr.Button("🔮 Get My Fortune", variant="primary", scale=2)
                history_btn = gr.Button("📜 View History", variant="secondary", scale=1)
                lucky_btn = gr.Button("🎲 Lucky Numbers", variant="secondary", scale=1)
            
            fortune_output = gr.Textbox(
                label="🌟 Your Fortune",
                lines=5,
                interactive=False,
                placeholder="Click 'Get My Fortune' to reveal your destiny..."
            )
            
            def get_player_fortune():
                # Get current player (simplified - in real implementation use proper session management)
                current_players = list(game_world.players.keys())
                if not current_players:
                    return "❌ You must be in the game to receive a fortune reading!"
                
                player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                player_name = game_world.players[player_id].name
                
                return self.get_daily_fortune(player_id, player_name)
            
            def get_player_history():
                current_players = list(game_world.players.keys())
                if not current_players:
                    return "❌ You must be in the game to view your fortune history!"
                
                player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                return self.get_fortune_history(player_id)
            
            def get_lucky_numbers():
                current_players = list(game_world.players.keys())
                if not current_players:
                    return "❌ You must be in the game to receive lucky numbers!"
                
                player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                return self.generate_lucky_numbers(player_id)
            
            fortune_btn.click(get_player_fortune, outputs=[fortune_output])
            history_btn.click(get_player_history, outputs=[fortune_output])
            lucky_btn.click(get_lucky_numbers, outputs=[fortune_output])
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle fortune teller commands via private messages"""
        cmd = command.strip().lower()
        player_name = game_world.players.get(player_id, {}).get('name', 'Traveler')
        
        if cmd in ['fortune', 'predict', 'future', 'tell']:
            return f"🔮 **Mystic Fortune Teller whispers:**\n\n{self.get_daily_fortune(player_id, player_name)}"
        
        elif cmd in ['history', 'past', 'previous']:
            return f"📜 **Your Fortune History:**\n\n{self.get_fortune_history(player_id)}"
        
        elif cmd in ['lucky', 'numbers', 'luck']:
            return f"🎲 **Lucky Numbers:**\n\n{self.generate_lucky_numbers(player_id)}"
        
        else:
            return ("🔮 **Mystic Fortune Teller:**\n\n"
                   "I can help you with:\n"
                   "• Say 'fortune' for your daily prediction\n"
                   "• Say 'history' to see past fortunes\n"
                   "• Say 'lucky' for your lucky numbers")
    
    def get_daily_fortune(self, player_id: str, player_name: str) -> str:
        """Get or generate daily fortune for player"""
        today = time.strftime("%Y-%m-%d")
        
        # Check if player already got fortune today
        if player_id in self.player_fortunes:
            player_data = self.player_fortunes[player_id]
            if player_data.get('last_fortune_date') == today:
                return (f"**{player_name}**, I have already revealed your destiny for today:\n\n"
                       f"✨ *{player_data['last_fortune']}*\n\n"
                       f"Return tomorrow for new guidance...")
        
        # Generate new fortune
        fortune = random.choice(self.fortunes)
        
        # Store fortune
        if player_id not in self.player_fortunes:
            self.player_fortunes[player_id] = {'history': []}
        
        self.player_fortunes[player_id].update({
            'last_fortune': fortune,
            'last_fortune_date': today
        })
        
        self.player_fortunes[player_id]['history'].append({
            'date': today,
            'fortune': fortune,
            'timestamp': time.time()
        })
        
        # Keep only last 10 fortunes
        if len(self.player_fortunes[player_id]['history']) > 10:
            self.player_fortunes[player_id]['history'] = self.player_fortunes[player_id]['history'][-10:]
        
        return (f"**{player_name}**, the crystal ball reveals your destiny...\n\n"
               f"✨ *{fortune}*\n\n"
               f"May this wisdom guide your path, brave adventurer!")
    
    def get_fortune_history(self, player_id: str) -> str:
        """Get player's fortune history"""
        if player_id not in self.player_fortunes or not self.player_fortunes[player_id].get('history'):
            return "The mists show no past... you have not sought guidance before."
        
        history = self.player_fortunes[player_id]['history']
        result = "**Your Past Fortunes:**\n\n"
        
        for i, entry in enumerate(reversed(history[-5:]), 1):  # Last 5 fortunes
            result += f"**{entry['date']}** - {entry['fortune']}\n\n"
        
        return result
    
    def generate_lucky_numbers(self, player_id: str) -> str:
        """Generate lucky numbers based on player ID and current date"""
        # Use player ID and date as seed for consistent daily numbers
        seed_str = f"{player_id}_{time.strftime('%Y-%m-%d')}"
        random.seed(hash(seed_str) % (2**32))
        
        lucky_nums = sorted(random.sample(range(1, 100), 6))
        
        # Reset random seed
        random.seed()
        
        numbers_str = " • ".join(map(str, lucky_nums))
        
        return (f"🎲 **Your Lucky Numbers for Today:**\n\n"
               f"✨ {numbers_str} ✨\n\n"
               f"These numbers carry special energy today. "
               f"Use them wisely in your adventures!")
```

---

## Advanced Add-on with State Management

Here's a more complex example - a **Blacksmith NPC** that can upgrade weapons and manage an inventory:

```python
import json
from datetime import datetime, timedelta

class BlacksmithAddon(NPCAddon):
    """Advanced Blacksmith NPC with weapon upgrading and inventory management"""
    
    def __init__(self):
        self.weapons_catalog = {
            'iron_sword': {'name': 'Iron Sword', 'base_damage': 10, 'upgrade_cost': 50},
            'steel_sword': {'name': 'Steel Sword', 'base_damage': 15, 'upgrade_cost': 100},
            'silver_sword': {'name': 'Silver Sword', 'base_damage': 20, 'upgrade_cost': 200},
            'mithril_sword': {'name': 'Mithril Sword', 'base_damage': 30, 'upgrade_cost': 500},
        }
        
        self.player_weapons: Dict[str, Dict] = {}  # player_id -> weapon data
        self.upgrade_queue: List[Dict] = []  # Weapons being upgraded
        self.shop_inventory = self.initialize_shop_inventory()
    
    def initialize_shop_inventory(self):
        """Initialize blacksmith shop inventory"""
        return {
            'iron_ore': {'name': 'Iron Ore', 'price': 25, 'stock': 50},
            'steel_ingot': {'name': 'Steel Ingot', 'price': 75, 'stock': 30},
            'silver_ore': {'name': 'Silver Ore', 'price': 150, 'stock': 20},
            'enchant_stone': {'name': 'Enchantment Stone', 'price': 300, 'stock': 10},
            'repair_kit': {'name': 'Weapon Repair Kit', 'price': 40, 'stock': 25},
        }
    
    @property
    def addon_id(self) -> str:
        return "blacksmith"
    
    @property
    def addon_name(self) -> str:
        return "⚒️ Master Blacksmith"
    
    def get_interface(self) -> gr.Component:
        with gr.Column() as interface:
            gr.Markdown("""
            ## ⚒️ Master Blacksmith Forge
            
            *Welcome to the finest smithy in the realm!*
            
            **Services:**
            - 🗡️ **Weapon Upgrades** - Enhance your weapons for better damage
            - 🛒 **Shop** - Buy materials and repair kits
            - 📦 **Inventory** - View your weapons and materials
            - 🔧 **Repairs** - Fix damaged equipment
            """)
            
            with gr.Tabs():
                with gr.Tab("🗡️ Weapon Upgrade"):
                    with gr.Row():
                        weapon_select = gr.Dropdown(
                            choices=list(self.weapons_catalog.keys()),
                            label="Select Weapon to Upgrade",
                            value="iron_sword"
                        )
                        upgrade_level = gr.Number(
                            label="Upgrade Level (+1 to +10)",
                            value=1,
                            minimum=1,
                            maximum=10
                        )
                    
                    upgrade_info = gr.HTML(label="Upgrade Information")
                    upgrade_btn = gr.Button("⚒️ Start Upgrade", variant="primary")
                    upgrade_result = gr.Textbox(label="Result", lines=5)
                    
                    def calculate_upgrade_info(weapon, level):
                        if weapon in self.weapons_catalog:
                            weapon_data = self.weapons_catalog[weapon]
                            base_cost = weapon_data['upgrade_cost']
                            total_cost = base_cost * level * (level + 1) // 2  # Progressive cost
                            new_damage = weapon_data['base_damage'] + (level * 2)
                            time_required = level * 30  # 30 seconds per level
                            
                            return f"""
                            <div style="background: #f0f8ff; padding: 15px; border-radius: 8px; border-left: 4px solid #4682b4;">
                                <h4>🗡️ {weapon_data['name']} +{level}</h4>
                                <p><strong>Base Damage:</strong> {weapon_data['base_damage']} → {new_damage}</p>
                                <p><strong>Upgrade Cost:</strong> {total_cost} gold</p>
                                <p><strong>Time Required:</strong> {time_required} seconds</p>
                            </div>
                            """
                        return "Select a weapon to see upgrade information."
                    
                    weapon_select.change(calculate_upgrade_info, [weapon_select, upgrade_level], upgrade_info)
                    upgrade_level.change(calculate_upgrade_info, [weapon_select, upgrade_level], upgrade_info)
                    
                    def handle_upgrade(weapon, level):
                        current_players = list(game_world.players.keys())
                        if not current_players:
                            return "❌ You must be in the game to upgrade weapons!"
                        
                        player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                        return self.start_weapon_upgrade(player_id, weapon, int(level))
                    
                    upgrade_btn.click(handle_upgrade, [weapon_select, upgrade_level], upgrade_result)
                
                with gr.Tab("🛒 Shop"):
                    shop_display = gr.HTML()
                    
                    with gr.Row():
                        item_select = gr.Dropdown(
                            choices=list(self.shop_inventory.keys()),
                            label="Select Item",
                            value=list(self.shop_inventory.keys())[0]
                        )
                        quantity = gr.Number(label="Quantity", value=1, minimum=1, maximum=99)
                    
                    buy_btn = gr.Button("💰 Purchase", variant="primary")
                    purchase_result = gr.Textbox(label="Purchase Result", lines=3)
                    
                    def update_shop_display():
                        html = "<div style='background: #f9f9f9; padding: 15px; border-radius: 8px;'>"
                        html += "<h4>🛒 Shop Inventory</h4>"
                        for item_id, item_data in self.shop_inventory.items():
                            html += f"""
                            <div style='margin: 10px 0; padding: 10px; background: white; border-radius: 4px;'>
                                <strong>{item_data['name']}</strong><br>
                                Price: {item_data['price']} gold | Stock: {item_data['stock']}
                            </div>
                            """
                        html += "</div>"
                        return html
                    
                    def handle_purchase(item, qty):
                        current_players = list(game_world.players.keys())
                        if not current_players:
                            return "❌ You must be in the game to make purchases!"
                        
                        player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                        return self.purchase_item(player_id, item, int(qty))
                    
                    buy_btn.click(handle_purchase, [item_select, quantity], purchase_result)
                    
                    # Update shop display on tab load
                    shop_display.value = update_shop_display()
                
                with gr.Tab("📦 My Weapons"):
                    refresh_btn = gr.Button("🔄 Refresh Inventory")
                    inventory_display = gr.JSON(label="Your Weapons & Materials")
                    
                    def refresh_inventory():
                        current_players = list(game_world.players.keys())
                        if not current_players:
                            return {"error": "You must be in the game to view inventory!"}
                        
                        player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                        return self.get_player_inventory(player_id)
                    
                    refresh_btn.click(refresh_inventory, outputs=inventory_display)
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle blacksmith commands via private messages"""
        cmd_parts = command.strip().lower().split()
        cmd = cmd_parts[0] if cmd_parts else ""
        
        player = game_world.players.get(player_id)
        player_name = player.name if player else "Traveler"
        
        if cmd in ['upgrade', 'enhance']:
            if len(cmd_parts) < 2:
                return ("⚒️ **Master Blacksmith:**\n\n"
                       "To upgrade a weapon, specify: `upgrade [weapon_name] [level]`\n"
                       f"Available weapons: {', '.join(self.weapons_catalog.keys())}")
            
            weapon = cmd_parts[1]
            level = int(cmd_parts[2]) if len(cmd_parts) > 2 else 1
            
            return self.start_weapon_upgrade(player_id, weapon, level)
        
        elif cmd == 'shop':
            return self.format_shop_for_message()
        
        elif cmd == 'inventory':
            inventory = self.get_player_inventory(player_id)
            return f"📦 **Your Inventory:**\n\n{json.dumps(inventory, indent=2)}"
        
        elif cmd in ['buy', 'purchase']:
            if len(cmd_parts) < 2:
                return "💰 Specify what you want to buy: `buy [item_name] [quantity]`"
            
            item = cmd_parts[1]
            quantity = int(cmd_parts[2]) if len(cmd_parts) > 2 else 1
            
            return self.purchase_item(player_id, item, quantity)
        
        else:
            return ("⚒️ **Master Blacksmith:**\n\n"
                   "I can help you with:\n"
                   "• `upgrade [weapon] [level]` - Upgrade weapons\n"
                   "• `shop` - View available items\n"
                   "• `buy [item] [qty]` - Purchase materials\n"
                   "• `inventory` - Check your weapons")
    
    def start_weapon_upgrade(self, player_id: str, weapon_type: str, level: int) -> str:
        """Start weapon upgrade process"""
        if weapon_type not in self.weapons_catalog:
            return f"❌ Unknown weapon type: {weapon_type}"
        
        if level < 1 or level > 10:
            return "❌ Upgrade level must be between 1 and 10"
        
        weapon_data = self.weapons_catalog[weapon_type]
        cost = weapon_data['upgrade_cost'] * level * (level + 1) // 2
        
        # Check if player has enough gold (simplified - use game's gold system)
        player = game_world.players.get(player_id)
        if not player or player.gold < cost:
            return f"❌ Insufficient gold! Need {cost} gold for this upgrade."
        
        # Deduct gold
        player.gold -= cost
        
        # Add to upgrade queue
        upgrade_id = f"upgrade_{int(time.time())}_{player_id}"
        completion_time = time.time() + (level * 30)  # 30 seconds per level
        
        self.upgrade_queue.append({
            'id': upgrade_id,
            'player_id': player_id,
            'weapon_type': weapon_type,
            'level': level,
            'completion_time': completion_time
        })
        
        return (f"⚒️ **Upgrade Started!**\n\n"
               f"Weapon: {weapon_data['name']} +{level}\n"
               f"Cost: {cost} gold (paid)\n"
               f"Completion: {level * 30} seconds\n\n"
               f"Your weapon is now being forged...")
    
    def purchase_item(self, player_id: str, item_id: str, quantity: int) -> str:
        """Handle item purchases"""
        if item_id not in self.shop_inventory:
            return f"❌ Item '{item_id}' not available"
        
        item = self.shop_inventory[item_id]
        
        if quantity > item['stock']:
            return f"❌ Only {item['stock']} {item['name']} in stock"
        
        total_cost = item['price'] * quantity
        player = game_world.players.get(player_id)
        
        if not player or player.gold < total_cost:
            return f"❌ Need {total_cost} gold for this purchase"
        
        # Process purchase
        player.gold -= total_cost
        item['stock'] -= quantity
        
        # Add to player inventory
        if player_id not in self.player_weapons:
            self.player_weapons[player_id] = {'materials': {}}
        
        materials = self.player_weapons[player_id].setdefault('materials', {})
        materials[item_id] = materials.get(item_id, 0) + quantity
        
        return (f"✅ **Purchase Successful!**\n\n"
               f"Bought: {quantity}x {item['name']}\n"
               f"Cost: {total_cost} gold\n"
               f"Remaining gold: {player.gold}")
    
    def get_player_inventory(self, player_id: str) -> Dict:
        """Get player's weapon and material inventory"""
        if player_id not in self.player_weapons:
            return {"weapons": [], "materials": {}}
        
        return self.player_weapons[player_id]
    
    def format_shop_for_message(self) -> str:
        """Format shop inventory for private message"""
        result = "🛒 **Blacksmith Shop**\n\n"
        for item_id, item_data in self.shop_inventory.items():
            result += f"**{item_data['name']}** - {item_data['price']} gold (Stock: {item_data['stock']})\n"
        
        result += "\nTo buy: `buy [item_name] [quantity]`"
        return result
```

---

## MCP-Powered Add-on

Here's how to create an add-on that connects to an external MCP server:

```python
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from contextlib import AsyncExitStack

class WeatherOracleAddon(NPCAddon):
    """Weather Oracle powered by external MCP weather service"""
    
    def __init__(self, mcp_server_url: str = "https://chris4k-weather.hf.space/gradio_api/mcp/sse"):
        self.mcp_server_url = mcp_server_url
        self.mcp_client = None
        self.connected = False
        self.tools = []
        self.exit_stack = None
        
        # Set up event loop for async operations
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        # Auto-connect on initialization
        self.connect_to_mcp()
    
    @property
    def addon_id(self) -> str:
        return "weather_oracle"
    
    @property
    def addon_name(self) -> str:
        return "🌤️ Weather Oracle"
    
    def connect_to_mcp(self) -> str:
        """Connect to the MCP weather server"""
        return self.loop.run_until_complete(self._connect())
    
    async def _connect(self) -> str:
        try:
            # Clean up previous connection
            if self.exit_stack:
                await self.exit_stack.aclose()
            
            self.exit_stack = AsyncExitStack()
            
            # Connect to SSE MCP server
            sse_transport = await self.exit_stack.enter_async_context(
                sse_client(self.mcp_server_url)
            )
            read_stream, write_callable = sse_transport
            
            self.mcp_client = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_callable)
            )
            await self.mcp_client.initialize()
            
            # Get available tools
            response = await self.mcp_client.list_tools()
            self.tools = response.tools
            
            self.connected = True
            tool_names = [tool.name for tool in self.tools]
            return f"✅ Connected to weather server! Tools: {', '.join(tool_names)}"
            
        except Exception as e:
            self.connected = False
            return f"❌ Connection failed: {str(e)}"
    
    def get_interface(self) -> gr.Component:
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
            
            def handle_weather_request(location: str):
                current_players = list(game_world.players.keys())
                if not current_players:
                    return "❌ You must be in the game to consult the weather spirits!"
                
                player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
                
                return self.get_weather_prediction(location, player_id)
            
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
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle weather oracle commands via private messages"""
        cmd = command.strip()
        
        if not cmd:
            return ("🌤️ **Weather Oracle whispers:**\n\n"
                   "Ask me about the weather in any city!\n"
                   "Format: 'City, Country' (e.g., 'Berlin, Germany')")
        
        # Treat any non-empty command as a location request
        result = self.get_weather_prediction(cmd, player_id)
        return f"🌤️ **Weather Oracle reveals:**\n\n{result}"
    
    def get_weather_prediction(self, location: str, player_id: str = None) -> str:
        """Get weather prediction for location"""
        if not self.connected:
            # Try to reconnect
            connect_result = self.connect_to_mcp()
            if not self.connected:
                return f"🌫️ The weather spirits are silent... Connection lost: {connect_result}"
        
        if not location.strip():
            return "🌪️ The spirits need to know which realm you seek knowledge about!"
        
        return self.loop.run_until_complete(self._get_weather_async(location, player_id))
    
    async def _get_weather_async(self, location: str, player_id: str = None) -> str:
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
                return "🌫️ The weather spirits have retreated... No weather tools available."
            
            # Call the MCP weather tool
            params = {"city": city, "country": country}
            result = await self.mcp_client.call_tool(weather_tool.name, params)
            
            # Extract and format the weather data
            content_text = self._extract_content(result)
            
            if not content_text:
                return "🌫️ The weather spirits speak in riddles I cannot decipher..."
            
            # Try to parse and format the weather data
            formatted_result = self._format_weather_response(content_text, city, country)
            
            # Log the interaction
            if player_id and player_id in game_world.players:
                player_name = game_world.players[player_id].name
                print(f"[WEATHER_ORACLE] {player_name} asked about weather in {location}")
            
            return formatted_result
            
        except Exception as e:
            return f"🌩️ The weather spirits are troubled: {str(e)}"
    
    def _extract_content(self, result) -> str:
        """Extract content from MCP response"""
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
        return content_text
    
    def _format_weather_response(self, content_text: str, city: str, country: str) -> str:
        """Format weather response in a mystical way"""
        try:
            # Try to parse as JSON
            parsed = json.loads(content_text)
            if isinstance(parsed, dict):
                if 'error' in parsed:
                    return f"🌫️ The spirits say: {parsed['error']}"
                
                # Format with mystical flair
                location_name = parsed.get('location', f"{city}, {country}")
                
                if 'current_weather' in parsed:
                    weather = parsed['current_weather']
                    temp = weather.get('temperature_celsius', 'Unknown')
                    conditions = weather.get('weather_description', 'mysterious')
                    wind = weather.get('wind_speed_kmh', 'calm')
                    humidity = weather.get('humidity_percent', 'balanced')
                    
                    return (f"🌍 **The spirits speak of {location_name}:**\n\n"
                           f"🌡️ **Temperature:** {temp}°C - The fire spirits dance at this warmth\n"
                           f"🌤️ **Conditions:** {conditions} - The sky spirits reveal their mood\n"
                           f"💨 **Wind:** {wind} km/h - The air spirits move with purpose\n"
                           f"💧 **Humidity:** {humidity}% - The water spirits' presence\n\n"
                           f"*May this knowledge guide your journey, brave traveler!*")
                
                elif 'temperature (°C)' in parsed:
                    temp = parsed.get('temperature (°C)', 'Unknown')
                    weather_code = parsed.get('weather_code', 'Unknown')
                    timezone = parsed.get('timezone', 'Unknown')
                    local_time = parsed.get('local_time', 'Unknown')
                    
                    return (f"🌍 **The ancient spirits whisper of {location_name}:**\n\n"
                           f"🌡️ **Sacred Temperature:** {temp}°C\n"
                           f"🌤️ **Weather Rune:** {weather_code}\n"
                           f"🕐 **Realm:** {timezone}\n"
                           f"🕒 **Current Time:** {local_time}\n\n"
                           f"*The weather spirits have spoken!*")
                
                else:
                    return f"✨ **Weather spirits reveal:**\n```\n{json.dumps(parsed, indent=2)}\n```"
                    
        except json.JSONDecodeError:
            # If not JSON, format as mystical text
            return f"🌟 **The weather spirits whisper:**\n\n{content_text}\n\n*Such is their ancient wisdom...*"
        
        return f"🌫️ The spirits speak in riddles: {content_text}"
```

---

## Integration into the Game

To integrate your new add-on into the game, follow these steps:

### 1. Register the Add-on

In your main game file (`app.py`), add your add-on to the `create_mmorpg_interface()` function:

```python
def create_mmorpg_interface():
    """Create the complete MMORPG interface with all features"""
    
    # Initialize add-ons
    read2burn_addon = Read2BurnMailboxAddon()
    game_world.addon_npcs['read2burn_mailbox'] = read2burn_addon
    
    # Add your new add-ons here
    fortune_teller_addon = FortuneTellerAddon()
    game_world.addon_npcs['fortune_teller'] = fortune_teller_addon
    
    blacksmith_addon = BlacksmithAddon()
    game_world.addon_npcs['blacksmith'] = blacksmith_addon
    
    weather_oracle_addon = WeatherOracleAddon()
    game_world.addon_npcs['weather_oracle'] = weather_oracle_addon
    
    # ... rest of the interface code
```

### 2. Add NPC to the World

Add your NPC to the game world's NPC dictionary:

```python
def __init__(self):
    self.npcs: Dict[str, Dict] = {
        # ... existing NPCs ...
        
        'fortune_teller': {
            'id': 'fortune_teller',
            'name': 'Mystic Zelda',
            'x': 125, 'y': 75,
            'char': '🔮',
            'type': 'addon'
        },
        'blacksmith': {
            'id': 'blacksmith',
            'name': 'Master Forge',
            'x': 400, 'y': 300,
            'char': '⚒️',
            'type': 'addon'
        },
        # weather_oracle already exists
    }
```

### 3. Add Interface Tab

Add your add-on's interface to the NPC Add-ons tab:

```python
with gr.Tab("🤖 NPC Add-ons"):
    with gr.Tabs() as addon_tabs:
        # Existing add-ons
        with gr.Tab("🔥 Read2Burn Mailbox"):
            read2burn_addon.get_interface()
        
        with gr.Tab("🌤️ Weather Oracle"):
            weather_oracle_addon.get_interface()
        
        # Add your new add-ons here
        with gr.Tab("🔮 Fortune Teller"):
            fortune_teller_addon.get_interface()
        
        with gr.Tab("⚒️ Blacksmith"):
            blacksmith_addon.get_interface()
```

---

## Best Practices

### 1. Error Handling

Always include proper error handling in your add-ons:

```python
def handle_command(self, player_id: str, command: str) -> str:
    try:
        # Your command logic here
        return self.process_command(player_id, command)
    except Exception as e:
        print(f"[{self.addon_id}] Error: {e}")
        return f"⚠️ Something went wrong: {str(e)}"
```

### 2. Player Validation

Always validate that players exist before processing commands:

```python
def get_current_player(self):
    """Get the current active player safely"""
    current_players = list(game_world.players.keys())
    if not current_players:
        return None, "❌ You must be in the game to use this service!"
    
    player_id = max(current_players, key=lambda pid: game_world.players[pid].last_active)
    player = game_world.players.get(player_id)
    
    if not player:
        return None, "❌ Player not found!"
    
    return player, None
```

### 3. State Persistence

For add-ons that maintain state, consider implementing save/load functionality:

```python
import json
import os

class StatefulAddon(NPCAddon):
    def __init__(self):
        self.state_file = f"addon_state_{self.addon_id}.json"
        self.load_state()
    
    def save_state(self):
        """Save add-on state to file"""
        try:
            state_data = {
                'player_data': self.player_data,
                'global_settings': self.global_settings,
                'last_saved': time.time()
            }
            with open(self.state_file, 'w') as f:
                json.dump(state_data, f, indent=2)
        except Exception as e:
            print(f"[{self.addon_id}] Failed to save state: {e}")
    
    def load_state(self):
        """Load add-on state from file"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r') as f:
                    state_data = json.load(f)
                    self.player_data = state_data.get('player_data', {})
                    self.global_settings = state_data.get('global_settings', {})
            else:
                self.player_data = {}
                self.global_settings = {}
        except Exception as e:
            print(f"[{self.addon_id}] Failed to load state: {e}")
            self.player_data = {}
            self.global_settings = {}
```

### 4. Async Operations

For add-ons that need to perform async operations (like MCP calls), use proper async handling:

```python
def sync_wrapper_for_async_function(self, *args, **kwargs):
    """Wrapper to run async functions in sync context"""
    if not hasattr(self, 'loop') or self.loop.is_closed():
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
    
    return self.loop.run_until_complete(self.async_function(*args, **kwargs))
```

### 5. Resource Management

Clean up resources properly:

```python
def __del__(self):
    """Cleanup when add-on is destroyed"""
    if hasattr(self, 'exit_stack') and self.exit_stack:
        try:
            asyncio.run(self.exit_stack.aclose())
        except:
            pass
    
    self.save_state()  # Save state before destruction
```

---

## Troubleshooting

### Common Issues

1. **Add-on not appearing in interface**
   - Check that you registered it in `game_world.addon_npcs`
   - Verify the addon_id matches the NPC ID
   - Ensure no exceptions in `get_interface()`

2. **Private messages not working**
   - Verify `handle_command()` is implemented
   - Check that the NPC ID exists in `game_world.npcs`
   - Make sure the addon is registered correctly

3. **MCP connection issues**
   - Check the MCP server URL is correct
   - Verify the server is running and accessible
   - Look for async/await issues in your code

4. **State not persisting**
   - Implement proper save/load methods
   - Handle file permissions issues
   - Check for JSON serialization errors

### Debug Tips

1. **Add logging** to your add-ons:
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(f"addon_{self.addon_id}")

def handle_command(self, player_id: str, command: str) -> str:
    logger.debug(f"Received command '{command}' from player {player_id}")
    # ... rest of method
```

2. **Test your add-on standalone**:
```python
if __name__ == "__main__":
    # Test your add-on independently
    addon = YourAddon()
    test_result = addon.handle_command("test_player", "test command")
    print(f"Test result: {test_result}")
```

3. **Use the browser console** to debug Gradio interface issues

4. **Check the game's world events** for proximity detection issues

---

## Advanced Features

### Dynamic Add-on Loading

You can implement dynamic add-on loading for hot-swapping add-ons:

```python
import importlib
import os

def load_addon_from_file(filepath: str, addon_class_name: str):
    """Dynamically load an add-on from a Python file"""
    try:
        spec = importlib.util.spec_from_file_location("dynamic_addon", filepath)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        addon_class = getattr(module, addon_class_name)
        return addon_class()
    except Exception as e:
        print(f"Failed to load addon from {filepath}: {e}")
        return None
```

### Configuration Files

Use configuration files for add-on settings:

```python
import yaml

class ConfigurableAddon(NPCAddon):
    def __init__(self, config_file: str = None):
        self.config = self.load_config(config_file or f"{self.addon_id}_config.yaml")
    
    def load_config(self, config_file: str):
        try:
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
        except:
            return self.get_default_config()
    
    def get_default_config(self):
        return {
            'enabled': True,
            'max_operations_per_player': 10,
            'cooldown_seconds': 30
        }
```

This comprehensive guide should give you everything you need to create powerful, feature-rich NPC add-ons for the MMORPG game!
