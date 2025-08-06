"""
Magic Shop Add-on - Self-contained NPC with position, registration, and UI.

This demonstrates the weather addon pattern where everything is contained in one file:
- NPC configuration with position
- Command handling 
- UI interface
- Auto-registration through global instance

No manual edits to other files required!
"""

import time
import gradio as gr
from typing import Dict, Any, List, Optional
from ..interfaces.npc_addon import NPCAddon


class MagicShopAddon(NPCAddon):
    """Self-contained magic shop NPC that handles all aspects in one file."""
    
    def __init__(self):
        super().__init__()  # This auto-registers the addon!
        
        # Shop inventory
        self.spell_inventory = {
            "healing_spell": {
                "name": "🌟 Basic Healing Spell",
                "price": 100,
                "stock": 8,
                "description": "Restores 50 health points",
                "level_required": 1
            },
            "fireball_spell": {
                "name": "🔥 Fireball Spell", 
                "price": 250,
                "stock": 5,
                "description": "Deals fire damage to enemies",
                "level_required": 3
            },
            "teleport_scroll": {
                "name": "✨ Teleportation Scroll",
                "price": 500,
                "stock": 3,
                "description": "Instantly travel to marked locations",
                "level_required": 5
            },
            "mana_potion": {
                "name": "🧪 Greater Mana Potion",
                "price": 75,
                "stock": 12,
                "description": "Restores 100 mana points",
                "level_required": 1
            }
        }
        
        # Shop stats
        self.total_sales = 0
        self.customers_served = []
        self.last_restock = time.strftime("%Y-%m-%d %H:%M:%S")
    
    @property
    def addon_id(self) -> str:
        """Unique identifier for this add-on"""
        return "magic_shop"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "🪄 Enchanted Magic Shop"
    
    @property
    def npc_config(self) -> Dict[str, Any]:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'magic_shop_keeper',
            'name': '🧙‍♀️ Mystical Mage Elara',
            'x': 550, 'y': 450,  # Position in the game world
            'char': '🧙‍♀️',
            'type': 'magic_shop',
            'description': 'Wise mage selling powerful spells and magical items'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "🪄 Magic Shop"
    
    def get_interface(self) -> gr.Component:
        """Create the Gradio interface for the magic shop"""
        with gr.Column() as interface:
            # Header with shop info
            gr.Markdown(f"""
            ## 🪄 {self.addon_name}
            
            *Greetings, brave adventurer! I am Elara, keeper of ancient magics.*
            
            **📍 Shop Location:** ({self.npc_config['x']}, {self.npc_config['y']})
            **👥 Customers Served:** {len(self.customers_served)}
            **💰 Total Sales:** {self.total_sales} gold
            **📦 Last Restock:** {self.last_restock}
            
            ---
            """)
            
            with gr.Tabs():
                # Shop inventory tab
                with gr.Tab("🛒 Spell Catalog"):
                    gr.Markdown("### ✨ Available Magical Items")
                    
                    # Create inventory display
                    inventory_data = []
                    for item_id, item in self.spell_inventory.items():
                        inventory_data.append({
                            "Item": item["name"],
                            "Price": f"{item['price']} gold",
                            "Stock": item["stock"],
                            "Level Req.": item["level_required"],
                            "Description": item["description"]
                        })
                    
                    inventory_display = gr.DataFrame(
                        value=inventory_data,
                        label="📜 Spell Inventory",
                        interactive=False
                    )
                    
                    # Purchase interface
                    with gr.Row():
                        item_dropdown = gr.Dropdown(
                            label="🎯 Select Spell/Item",
                            choices=[(item["name"], key) for key, item in self.spell_inventory.items()],
                            value=None
                        )
                        quantity_input = gr.Number(
                            label="📊 Quantity",
                            value=1,
                            minimum=1,
                            maximum=10
                        )
                    
                    purchase_btn = gr.Button("💰 Purchase", variant="primary", size="lg")
                    
                    purchase_result = gr.Textbox(
                        label="🧾 Transaction Result",
                        lines=4,
                        interactive=False
                    )
                    
                    def handle_purchase(item_key, qty):
                        if not item_key:
                            return "❌ Please select an item first!"
                        
                        if item_key not in self.spell_inventory:
                            return "❌ Item not found in inventory!"
                        
                        item = self.spell_inventory[item_key]
                        
                        if qty > item["stock"]:
                            return f"❌ Sorry! Only {item['stock']} {item['name']} in stock."
                        
                        total_cost = item["price"] * qty
                        
                        # Simulate purchase (in real game, check player gold)
                        self.spell_inventory[item_key]["stock"] -= qty
                        self.total_sales += total_cost
                        
                        return f"""✅ **Purchase Successful!**
                        
**Item:** {item['name']}
**Quantity:** {qty}
**Unit Price:** {item['price']} gold
**Total Cost:** {total_cost} gold

**Remaining Stock:** {self.spell_inventory[item_key]['stock']}

*Thank you for your patronage! May these enchantments serve you well!*"""
                    
                    purchase_btn.click(
                        handle_purchase,
                        inputs=[item_dropdown, quantity_input],
                        outputs=[purchase_result]
                    )
                
                # Shop information tab
                with gr.Tab("ℹ️ Shop Info"):
                    gr.Markdown("""
                    ### 🏪 About Elara's Magic Shop
                    
                    Welcome to the most enchanted emporium in the realm! I've been practicing
                    the magical arts for over 200 years, and my shop contains only the finest
                    spells and potions.
                    
                    #### 📋 Services Offered:
                    - 🔮 **Spell Sales** - Powerful magic for every adventurer
                    - 🧪 **Potion Brewing** - Restore health and mana
                    - 📜 **Scroll Creation** - Portable magic for travel
                    - 🎓 **Magic Consultation** - Learn about spell mechanics
                    
                    #### 🕐 Shop Hours:
                    - **Open:** Always available for brave souls
                    - **Restocking:** Weekly shipments from the Mage Tower
                    - **Special Orders:** Available for rare enchantments
                    
                    #### 💡 Pro Tips:
                    - Higher level spells require more experience
                    - Potions stack in your inventory
                    - Scrolls are one-time use items
                    - Ask about bulk discounts for guilds!
                    """)
                    
                    # Current shop stats
                    shop_stats = gr.JSON(
                        label="📊 Shop Statistics",
                        value={
                            "total_items_in_stock": sum(item["stock"] for item in self.spell_inventory.values()),
                            "most_expensive_item": max(self.spell_inventory.values(), key=lambda x: x["price"])["name"],
                            "cheapest_item": min(self.spell_inventory.values(), key=lambda x: x["price"])["name"],
                            "customers_today": len(self.customers_served),
                            "shop_established": "Year 1247 of the Third Age"
                        }
                    )
                
                # Commands help tab
                with gr.Tab("💬 Commands"):
                    gr.Markdown("""
                    ### 🎯 Private Message Commands
                    
                    Send these commands via private messages to Mystical Mage Elara:
                    
                    #### 🛒 Shopping Commands:
                    - `shop` - View available items and prices
                    - `buy <item_name> [quantity]` - Purchase magical items
                    - `stock` - Check current inventory levels
                    
                    #### ℹ️ Information Commands:
                    - `info` - Get shop information and location
                    - `hours` - Check shop hours and services
                    - `help` - Show all available commands
                    
                    #### 📊 Status Commands:
                    - `stats` - View shop statistics
                    - `history` - Check your purchase history
                    
                    #### 🎯 Example Usage:
                    ```
                    shop                    # See all items
                    buy healing_spell 2     # Buy 2 healing spells
                    info                    # Get shop details
                    stats                   # View shop statistics
                    ```
                    
                    *Walk near my shop in the game world to unlock the full experience!*
                    """)
        
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle magic shop commands via private messages"""
        if player_id not in self.customers_served:
            self.customers_served.append(player_id)
        
        parts = command.strip().split()
        if not parts:
            return self._show_help()
        
        cmd = parts[0].lower()
        
        if cmd == "shop":
            return self._show_shop_catalog()
        
        elif cmd == "buy":
            if len(parts) < 2:
                return "❓ Usage: `buy <item_name> [quantity]`\nExample: `buy healing_spell 2`"
            
            item_name = parts[1].lower()
            quantity = 1
            if len(parts) > 2:
                try:
                    quantity = int(parts[2])
                    if quantity < 1:
                        return "❌ Quantity must be at least 1!"
                except ValueError:
                    return "❌ Invalid quantity! Please use a number."
            
            return self._handle_purchase(player_id, item_name, quantity)
        
        elif cmd == "stock":
            return self._show_stock_levels()
        
        elif cmd == "info":
            return self._show_shop_info()
        
        elif cmd == "hours":
            return self._show_shop_hours()
        
        elif cmd == "stats":
            return self._show_shop_stats()
        
        elif cmd == "history":
            return self._show_customer_history(player_id)
        
        elif cmd == "help":
            return self._show_help()
        
        else:
            return f"❓ Unknown command: `{cmd}`\n\nTry `help` to see available commands."
    
    def _show_shop_catalog(self) -> str:
        """Display the complete shop catalog"""
        catalog = "🪄 **Elara's Magic Shop - Spell Catalog**\n\n"
        
        for item_id, item in self.spell_inventory.items():
            stock_status = "✅ In Stock" if item["stock"] > 0 else "❌ Sold Out"
            catalog += f"**{item['name']}**\n"
            catalog += f"• Price: {item['price']} gold\n"
            catalog += f"• Stock: {item['stock']} ({stock_status})\n"
            catalog += f"• Level Required: {item['level_required']}\n"
            catalog += f"• {item['description']}\n\n"
        
        catalog += f"💰 Total Sales Today: {self.total_sales} gold\n"
        catalog += f"👥 Customers Served: {len(self.customers_served)}\n\n"
        catalog += "*To purchase: `buy <item_name> [quantity]`*"
        
        return catalog
    
    def _handle_purchase(self, player_id: str, item_name: str, quantity: int) -> str:
        """Handle item purchase logic"""
        # Find item by name or ID
        item_key = None
        for key, item in self.spell_inventory.items():
            if key == item_name or item["name"].lower().replace(" ", "_") == item_name:
                item_key = key
                break
        
        if not item_key:
            available_items = ", ".join(self.spell_inventory.keys())
            return f"❌ Item '{item_name}' not found!\n\nAvailable items: {available_items}\n\nTry: `shop` to see the full catalog"
        
        item = self.spell_inventory[item_key]
        
        if item["stock"] < quantity:
            return f"❌ Sorry! Only {item['stock']} {item['name']} available.\n\nTry a smaller quantity or check back after restock."
        
        total_cost = item["price"] * quantity
        
        # Simulate purchase (in real game, check/deduct player gold)
        self.spell_inventory[item_key]["stock"] -= quantity
        self.total_sales += total_cost
        
        return f"""✅ **Purchase Successful!**

🎯 **Item:** {item['name']}
📊 **Quantity:** {quantity}
💰 **Total Cost:** {total_cost} gold
📦 **Remaining Stock:** {self.spell_inventory[item_key]['stock']}

*Your magical items have been added to your inventory!*
*May they serve you well on your adventures!*

Use `shop` to browse more items or `stats` to see shop statistics."""
    
    def _show_stock_levels(self) -> str:
        """Show current stock levels"""
        stock_report = "📦 **Current Stock Levels**\n\n"
        
        for item in self.spell_inventory.values():
            status_emoji = "🟢" if item["stock"] > 5 else "🟡" if item["stock"] > 0 else "🔴"
            stock_report += f"{status_emoji} **{item['name']}**: {item['stock']} available\n"
        
        stock_report += f"\n📅 **Last Restock:** {self.last_restock}"
        stock_report += "\n💡 *Low stock items will be restocked weekly*"
        
        return stock_report
    
    def _show_shop_info(self) -> str:
        """Show detailed shop information"""
        return f"""🏪 **Elara's Magic Shop Information**

🧙‍♀️ **Shopkeeper:** Mystical Mage Elara
📍 **Location:** ({self.npc_config['x']}, {self.npc_config['y']})
🏛️ **Shop Type:** Magical Items & Spell Emporium

**About the Shop:**
I've been practicing magic for over 200 years and offer only the finest
enchantments, potions, and scrolls. My shop serves adventurers of all 
levels, from novice spell-casters to master wizards.

**Specialties:**
• 🌟 Healing and restoration magic
• 🔥 Offensive spells and scrolls  
• 🧪 Mana and health potions
• ✨ Utility and travel magic

**Shop Guarantee:**
All items come with Elara's personal enchantment guarantee!
If a spell fails due to magical defect, return for full refund.

*Walk near my shop to access the full interface and advanced features!*"""
    
    def _show_shop_hours(self) -> str:
        """Show shop hours and services"""
        return """🕐 **Shop Hours & Services**

⏰ **Operating Hours:**
• Always open for adventurers in need
• Emergency magical supplies available 24/7
• Personal consultations by appointment

📦 **Restocking Schedule:**
• Weekly shipments from the Mage Tower
• Special orders processed every 3 days
• Rare items available on request

🎓 **Additional Services:**
• Spell identification and appraisal
• Magic item consultation
• Bulk orders for guilds (discount rates)
• Custom enchantment requests

💡 **Current Status:** 🟢 Open and fully stocked!"""
    
    def _show_shop_stats(self) -> str:
        """Show shop statistics"""
        total_items = sum(item["stock"] for item in self.spell_inventory.values())
        most_expensive = max(self.spell_inventory.values(), key=lambda x: x["price"])
        cheapest = min(self.spell_inventory.values(), key=lambda x: x["price"])
        
        return f"""📊 **Shop Statistics**

💰 **Sales Data:**
• Total Sales: {self.total_sales} gold
• Customers Served: {len(self.customers_served)}
• Average Sale: {self.total_sales // max(len(self.customers_served), 1)} gold

📦 **Inventory:**
• Total Items in Stock: {total_items}
• Most Expensive: {most_expensive['name']} ({most_expensive['price']} gold)
• Most Affordable: {cheapest['name']} ({cheapest['price']} gold)

🏆 **Shop Achievements:**
• Established: Year 1247 of the Third Age
• Reputation: ⭐⭐⭐⭐⭐ (5/5 stars)
• Mage Guild Certified: ✅ Premium Vendor

*Thank you for supporting local magical businesses!*"""
    
    def _show_customer_history(self, player_id: str) -> str:
        """Show customer interaction history"""
        return f"""👤 **Customer History for {player_id}**

📋 **Account Status:** Valued Customer
🎯 **First Visit:** Today (Welcome!)
💰 **Total Purchases:** Check your inventory for items
🏅 **Customer Level:** Novice Adventurer

**Recommended Items:**
• For beginners: Healing Spell + Mana Potion
• For adventurers: Fireball Spell
• For experts: Teleportation Scroll

💡 **Next Purchase Suggestion:**
Based on your level, I recommend starting with healing magic!

*Continue shopping to unlock loyalty rewards and discounts!*"""
    
    def _show_help(self) -> str:
        """Show all available commands"""
        return """🪄 **Elara's Magic Shop - Command Help**

**🛒 Shopping Commands:**
• `shop` - Browse the complete spell catalog
• `buy <item> [qty]` - Purchase magical items
• `stock` - Check current inventory levels

**ℹ️ Information Commands:**
• `info` - Shop location and details
• `hours` - Operating hours and services
• `stats` - View shop statistics
• `history` - Your customer history

**💡 Examples:**
• `shop` - See all available spells
• `buy healing_spell 2` - Buy 2 healing spells
• `buy mana_potion` - Buy 1 mana potion
• `stock` - Check what's available

**🎯 Item Names:**
• `healing_spell` - Basic healing magic
• `fireball_spell` - Fire damage spell
• `teleport_scroll` - Travel magic
• `mana_potion` - Mana restoration

*Visit my shop interface in the NPC Add-ons tab for the full experience!*
*Walk near my location at ({self.npc_config['x']}, {self.npc_config['y']}) in the game world!*"""
    
    def on_startup(self):
        """Called when the addon is loaded during game startup"""
        print(f"[{self.addon_id}] Elara's Magic Shop is now open for business!")
        print(f"[{self.addon_id}] Located at ({self.npc_config['x']}, {self.npc_config['y']}) with {len(self.spell_inventory)} magical items")
    
    def on_shutdown(self):
        """Called when the addon is unloaded during game shutdown"""
        print(f"[{self.addon_id}] Elara's Magic Shop is closing... Total sales: {self.total_sales} gold")


# Global instance - this triggers auto-registration!
# Just like weather_oracle_service at the bottom of weather_oracle_addon.py
magic_shop_addon = MagicShopAddon()


def auto_register(game_engine):
    """Auto-register the Magic Shop addon with the game engine."""
    try:
        # Create addon instance
        addon_instance = MagicShopAddon()
        
        # Get NPC config
        npc_config = {
            'id': 'magic_shop',
            'name': '🔮 Elara\'s Magic Shop',
            'x': 350, 'y': 100,
            'char': '🔮',
            'type': 'magic_shop',
            'personality': 'mystical'
        }
        
        # Register NPC in world
        npc_service = game_engine.get_npc_service()
        npc_service.register_npc(npc_config['id'], npc_config)
        
        # Register addon for command handling
        if not hasattr(game_engine.get_world(), 'addon_npcs'):
            game_engine.get_world().addon_npcs = {}
        game_engine.get_world().addon_npcs[npc_config['id']] = addon_instance
        
        # Call startup
        addon_instance.on_startup()
        
        print(f"[MagicShopAddon] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[MagicShopAddon] Error during auto-registration: {e}")
        return False
