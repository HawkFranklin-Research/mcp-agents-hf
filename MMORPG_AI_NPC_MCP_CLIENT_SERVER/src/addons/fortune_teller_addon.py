"""
Fortune Teller Add-on - Self-contained addon demonstrating the new auto-registration system.
"""

import random
import time
from typing import Dict, Any, Optional
import gradio as gr
from ..interfaces.npc_addon import NPCAddon


class FortuneTellerAddon(NPCAddon):
    """Self-contained Fortune Teller NPC that auto-registers and positions itself."""
    
    def __init__(self):
        super().__init__()  # This triggers auto-registration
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
        """Unique identifier for this add-on"""
        return "fortune_teller"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "🔮 Mystic Fortune Teller"
    
    @property
    def npc_config(self) -> Dict[str, Any]:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'fortune_teller',
            'name': 'Mystic Zelda',
            'x': 225, 'y': 75,
            'char': '🔮',
            'type': 'addon',
            'description': 'Wise fortune teller who can glimpse into your future'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "🔮 Fortune Teller"
    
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
            
            *Walk near me in the game world for personalized readings!*
            """)
            
            with gr.Row():
                fortune_btn = gr.Button("🔮 Get My Fortune", variant="primary", scale=2)
                history_btn = gr.Button("📜 View History", variant="secondary", scale=1)
                lucky_btn = gr.Button("🎲 Lucky Numbers", variant="secondary", scale=1)
            
            fortune_output = gr.Textbox(
                label="🌟 Your Fortune",
                lines=6,
                interactive=False,
                placeholder="Click 'Get My Fortune' to reveal your destiny..."
            )
            
            def get_player_fortune():
                """Get fortune for the active player"""
                # In a real implementation, you'd get the actual player ID
                # For demo purposes, we'll use a mock player
                mock_player_id = "demo_player"
                mock_player_name = "Brave Adventurer"
                return self.get_daily_fortune(mock_player_id, mock_player_name)
            
            def get_player_history():
                """Get fortune history for the active player"""
                mock_player_id = "demo_player"
                return self.get_fortune_history(mock_player_id)
            
            def get_lucky_numbers():
                """Generate lucky numbers for the active player"""
                mock_player_id = "demo_player"
                return self.generate_lucky_numbers(mock_player_id)
            
            # Wire up the interface
            fortune_btn.click(get_player_fortune, outputs=[fortune_output])
            history_btn.click(get_player_history, outputs=[fortune_output])
            lucky_btn.click(get_lucky_numbers, outputs=[fortune_output])
            
        return interface
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle Fortune Teller commands via private messages"""
        parts = command.strip().split(' ', 1)
        cmd = parts[0].lower()
        
        if cmd == "fortune":
            # Get player name from game world
            try:
                from ..core.world import game_world
                player_name = game_world.players.get(player_id, {}).get('name', 'Unknown Traveler')
            except:
                player_name = "Unknown Traveler"
            
            return self.get_daily_fortune(player_id, player_name)
        
        elif cmd == "history":
            return self.get_fortune_history(player_id)
        
        elif cmd == "lucky":
            return self.generate_lucky_numbers(player_id)
        
        elif cmd == "help":
            return """🔮 **Fortune Teller Commands:**

**fortune** - Get your daily fortune reading
**history** - View your fortune history
**lucky** - Generate lucky numbers for today
**help** - Show this help

🌟 **Example:** Send me "fortune" to receive mystical guidance!"""
        
        else:
            # If no specific command, treat as fortune request
            try:
                from ..core.world import game_world
                player_name = game_world.players.get(player_id, {}).get('name', 'Unknown Traveler')
            except:
                player_name = "Unknown Traveler"
            
            return self.get_daily_fortune(player_id, player_name)
    
    def get_daily_fortune(self, player_id: str, player_name: str) -> str:
        """Get or generate daily fortune for a player"""
        today = time.strftime("%Y-%m-%d")
        
        # Check if player already has a fortune for today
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
        
        return (f"🔮 **Greetings, {player_name}!**\n\n"
               f"The crystal ball swirls with mystical energy...\n\n"
               f"✨ *{fortune}*\n\n"
               f"💫 This fortune is yours until the dawn of a new day.")
    
    def get_fortune_history(self, player_id: str) -> str:
        """Get fortune history for a player"""
        if player_id not in self.player_fortunes or not self.player_fortunes[player_id].get('history'):
            return "📜 **Fortune History**\n\nYou have no fortune history yet. Request your first fortune to begin building your mystical record!"
        
        history = self.player_fortunes[player_id]['history']
        result = "📜 **Your Fortune History**\n\n"
        
        for entry in reversed(history[-5:]):  # Show last 5 fortunes
            result += f"**{entry['date']}:** {entry['fortune']}\n\n"
        
        if len(history) > 5:
            result += f"*...and {len(history) - 5} more in your mystical archives*"
        
        return result
    
    def generate_lucky_numbers(self, player_id: str) -> str:
        """Generate lucky numbers for a player"""
        # Use player ID as seed for consistent daily numbers
        today = time.strftime("%Y-%m-%d")
        seed = hash(f"{player_id}-{today}") % 2**31
        random.seed(seed)
        
        # Generate different types of lucky numbers
        lottery_numbers = sorted([random.randint(1, 49) for _ in range(6)])
        magic_number = random.randint(1, 100)
        lucky_color_index = random.randint(0, 6)
        lucky_colors = ["Red", "Blue", "Green", "Gold", "Silver", "Purple", "Orange"]
        lucky_color = lucky_colors[lucky_color_index]
        
        # Reset random seed
        random.seed()
        
        return (f"🎲 **Lucky Numbers for Today**\n\n"
               f"🎰 **Lottery Numbers:** {', '.join(map(str, lottery_numbers))}\n"
               f"✨ **Magic Number:** {magic_number}\n"
               f"🌈 **Lucky Color:** {lucky_color}\n\n"
               f"💫 *May fortune smile upon you this day!*")
    
    def on_startup(self):
        """Called when the addon is loaded during game startup"""
        print(f"[{self.addon_id}] Fortune Teller Mystic Zelda has awakened and is ready to divine your future!")
    
    def on_shutdown(self):
        """Called when the addon is unloaded during game shutdown"""
        print(f"[{self.addon_id}] The crystal ball dims as Mystic Zelda rests...")


# Auto-instantiate the addon for registration
fortune_teller_addon = FortuneTellerAddon()


def auto_register(game_engine):
    """Auto-register the Fortune Teller addon with the game engine."""
    try:
        # Create addon instance
        addon_instance = FortuneTellerAddon()
        
        # Get NPC config
        npc_config = {
            'id': 'fortune_teller',
            'name': '🔮 Mystic Zelda',
            'x': 150, 'y': 150,
            'char': '🔮',
            'type': 'mystic',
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
        
        print(f"[FortuneTellerAddon] Auto-registered successfully as self-contained addon")
        return True
        
    except Exception as e:
        print(f"[FortuneTellerAddon] Error during auto-registration: {e}")
        return False
