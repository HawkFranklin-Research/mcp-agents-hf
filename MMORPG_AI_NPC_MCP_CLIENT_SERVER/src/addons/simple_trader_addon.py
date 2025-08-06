"""
Simple Trader NPC Add-on - Self-contained NPC with automatic registration.
"""

import gradio as gr
from typing import Dict, List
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
    
    # ===== ADDON INTERFACE =====
    @property
    def addon_id(self) -> str:
        return "simple_trader"
    
    @property 
    def addon_name(self) -> str:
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
        parts = command.strip().split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == "buy" and len(parts) > 1:
            return self._handle_buy(player_id, parts[1])
        elif cmd == "inventory":
            return self._show_inventory()
        elif cmd == "help":
            return self._show_help()
        else:
            return "🛒 I don't understand that command. Try 'help' to see what I can do!"
    
    # ===== AUTO-REGISTRATION METHODS =====
    
    @classmethod
    def get_npc_config(cls) -> Dict:
        """Return the NPC configuration for automatic world registration."""
        return {
            'id': 'simple_trader',
            'name': '🛒 Simple Trader',
            'x': 450,  # Position on map
            'y': 150,
            'char': '🛒',  # Character emoji
            'type': 'addon',
            'personality': 'trader',
            'description': 'A friendly trader selling useful items'
        }
      # ===== PRIVATE METHODS =====
    
    # ===== PRIVATE METHODS =====
    
    def _handle_buy(self, player_id: str, item_name: str) -> str:
        """Handle buy command."""
        # Find item (case-insensitive)
        item_key = None
        for key in self.inventory.keys():
            if key.lower() == item_name.lower():
                item_key = key
                break
        
        if not item_key:
            return f"❌ I don't have '{item_name}' in stock. Try 'inventory' to see what's available."
        
        item = self.inventory[item_key]
        
        if item['stock'] <= 0:
            return f"❌ Sorry, {item_key} is out of stock!"
        
        # Simulate purchase (in real game, you'd check player's gold, etc.)
        item['stock'] -= 1
        self.sales_history.append({
            'player': player_id,
            'item': item_key,
            'price': item['price']
        })
        
        return f"✅ **Purchase Successful!**\n\n🛒 **Item:** {item_key}\n💰 **Price:** {item['price']} gold\n📦 **Stock Remaining:** {item['stock']}\n\nThank you for your business!"
    
    def _show_inventory(self) -> str:
        """Show current inventory."""
        if not self.inventory:
            return "📦 My shop is currently empty. Come back later!"
        
        result = "🛒 **Simple Trader Shop Inventory:**\n\n"
        for item, info in self.inventory.items():
            stock_status = "✅ In Stock" if info['stock'] > 0 else "❌ Out of Stock"
            result += f"**{item}**\n"
            result += f"💰 Price: {info['price']} gold\n"
            result += f"📦 Stock: {info['stock']}\n"
            result += f"📝 {info['description']}\n"
            result += f"Status: {stock_status}\n\n"
        
        result += "💬 Send me 'buy <item name>' to purchase!"
        return result
    
    def _show_help(self) -> str:
        """Show help information."""
        return """🛒 **Simple Trader Commands:**

**buy** `<item name>` - Purchase an item
**inventory** - See all available items
**help** - Show this help

📋 **Example Commands:**
• buy Health Potion
• buy magic scroll
• inventory

💰 **How to Trade:**
1. Check my inventory to see items and prices
2. Send me a buy command with the item name
3. Complete your purchase!

🏪 I'm here to help you gear up for your adventures!"""


# Global instance for easy access
simple_trader_addon = SimpleTraderAddon()


# Auto-registration function that can be called from game engine
def auto_register(game_engine):
    """Auto-register the Simple Trader addon with the game engine."""
    try:
        # Create addon instance
        addon_instance = SimpleTraderAddon()
        
        # Get NPC config
        npc_config = {
            'id': 'simple_trader',
            'name': '🛒 Simple Trader',
            'x': 300, 'y': 300,
            'char': '🛒',
            'type': 'trader',
            'personality': 'friendly'
        }
        
        # Register NPC in world
        npc_service = game_engine.get_npc_service()
        npc_service.register_npc(npc_config['id'], npc_config)
        
        # Register addon for command handling
        if not hasattr(game_engine.get_world(), 'addon_npcs'):
            game_engine.get_world().addon_npcs = {}
        game_engine.get_world().addon_npcs[npc_config['id']] = addon_instance
        
        print(f"[SimpleTrader] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[SimpleTrader] Error during auto-registration: {e}")
        return False
