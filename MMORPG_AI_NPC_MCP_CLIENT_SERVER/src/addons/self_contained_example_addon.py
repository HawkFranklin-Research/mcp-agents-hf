"""
Self-Contained Example Addon - Demonstrates the simplified addon system.

This addon automatically registers itself and requires no manual edits to system files.
"""

import time
import gradio as gr
from typing import Dict, Any, Optional

from ..interfaces.npc_addon import NPCAddon


class SelfContainedExampleAddon(NPCAddon):
    """Example self-contained addon that demonstrates auto-registration."""
    
    def __init__(self):
        super().__init__()
        self.interaction_count = 0
        self.last_interaction = None
        
    @property
    def addon_id(self) -> str:
        """Unique identifier for this add-on"""
        return "self_contained_example"
    
    @property
    def addon_name(self) -> str:
        """Display name for this add-on"""
        return "🎯 Self-Contained Example"
    
    @property
    def npc_config(self) -> Dict[str, Any]:
        """NPC configuration for auto-placement in world"""
        return {
            'id': 'self_contained_npc',
            'name': '🎯 Example Bot',
            'x': 400, 'y': 350,
            'char': '🎯',
            'type': 'example',
            'description': 'Self-contained addon demonstration NPC'
        }
    
    @property
    def ui_tab_name(self) -> str:
        """UI tab name for this addon"""
        return "🎯 Example Addon"
    
    def get_interface(self) -> gr.Component:
        """Return Gradio interface for this add-on"""
        with gr.Column():
            gr.Markdown("""
            ## 🎯 Self-Contained Example Addon
            
            This demonstrates the new simplified addon system where:
            - ✅ **Auto-Registration**: No manual file edits needed
            - ✅ **Self-Contained**: All config in one file
            - ✅ **Auto-Positioning**: NPC placed automatically
            - ✅ **UI Integration**: Tab created automatically
            
            ### Features:
            - Counter for interactions
            - Timestamp of last interaction
            - Example command processing
            - Automatic UI generation
            """)
            
            # Status display
            status_display = gr.JSON(
                label="📊 Addon Status",
                value={
                    "addon_id": self.addon_id,
                    "addon_name": self.addon_name,
                    "npc_position": f"({self.npc_config['x']}, {self.npc_config['y']})",
                    "interaction_count": self.interaction_count,
                    "last_interaction": self.last_interaction or "Never",
                    "status": "🟢 Active"
                }
            )
            
            # Test interaction
            with gr.Row():
                test_input = gr.Textbox(
                    label="🧪 Test Command",
                    placeholder="Type 'status', 'count', 'reset', or 'help'",
                    scale=3
                )
                test_btn = gr.Button("Send Command", variant="primary", scale=1)
            
            test_result = gr.Textbox(
                label="📤 Response",
                lines=3,
                interactive=False
            )
            
            def handle_test_command(command: str):
                """Handle test commands from the UI"""
                result = self.handle_command("ui_user", command)
                
                # Update status display
                updated_status = {
                    "addon_id": self.addon_id,
                    "addon_name": self.addon_name,
                    "npc_position": f"({self.npc_config['x']}, {self.npc_config['y']})",
                    "interaction_count": self.interaction_count,
                    "last_interaction": self.last_interaction or "Never",
                    "status": "🟢 Active"
                }
                
                return result, updated_status
            
            test_btn.click(
                handle_test_command,
                inputs=[test_input],
                outputs=[test_result, status_display]
            )
            
            test_input.submit(
                handle_test_command,
                inputs=[test_input],
                outputs=[test_result, status_display]
            )
            
            gr.Markdown("""
            ### 🔧 Development Notes:
            
            **File Location:** `src/addons/self_contained_example_addon.py`
            
            **No Manual Edits Required:**
            - ❌ No editing `world.py`
            - ❌ No editing `game_engine.py`
            - ❌ No editing `huggingface_ui.py`
            
            **Auto-Registration:**
            1. Inherits from `NPCAddon`
            2. Calls `super().__init__()` to register
            3. Implements required properties and methods
            4. Game engine auto-discovers on startup
            
            **Result:** Complete addon with NPC, UI, and commands!
            """)
            
        return gr.Column()  # Return a container component
    
    def handle_command(self, player_id: str, command: str) -> str:
        """Handle player commands via private messages"""
        self.interaction_count += 1
        self.last_interaction = time.strftime("%Y-%m-%d %H:%M:%S")
        
        cmd = command.strip().lower()
        
        if cmd == "help":
            return """🎯 **Example Addon Commands:**

**status** - Show addon status
**count** - Show interaction count  
**reset** - Reset interaction counter
**info** - Show addon information
**help** - Show this help message

*This is a demonstration of the self-contained addon system!*"""
        
        elif cmd == "status":
            return f"""🎯 **Example Addon Status:**

📊 **Interaction Count:** {self.interaction_count}
🕒 **Last Interaction:** {self.last_interaction}
📍 **NPC Position:** ({self.npc_config['x']}, {self.npc_config['y']})
🎮 **Player:** {player_id}
✅ **Status:** Active and responding"""
        
        elif cmd == "count":
            return f"🔢 **Interaction Count:** {self.interaction_count}"
        
        elif cmd == "reset":
            old_count = self.interaction_count
            self.interaction_count = 1  # Set to 1 because this command counts as an interaction
            return f"🔄 **Counter Reset!** Previous count: {old_count}, New count: {self.interaction_count}"
        
        elif cmd == "info":
            return f"""🎯 **Self-Contained Example Addon**

**ID:** `{self.addon_id}`
**Name:** {self.addon_name}
**Type:** Demonstration addon
**Features:** Auto-registration, UI integration, command processing

This addon demonstrates the new simplified system where all configuration, 
registration, and positioning is contained within the addon file itself!"""
        
        else:
            return f"""❓ **Unknown command:** `{command}`

Try one of these commands:
• `help` - Show available commands
• `status` - Show current status
• `count` - Show interaction count
• `info` - Show addon information

💡 *Tip: This addon auto-registered itself without any manual file edits!*"""
    
    def on_startup(self):
        """Called when the addon is loaded during game startup"""
        print(f"[{self.addon_id}] Self-contained example addon started successfully!")
        print(f"[{self.addon_id}] NPC positioned at ({self.npc_config['x']}, {self.npc_config['y']})")
        print(f"[{self.addon_id}] UI tab '{self.ui_tab_name}' will be created automatically")
    
    def on_shutdown(self):
        """Called when the addon is unloaded during game shutdown"""
        print(f"[{self.addon_id}] Self-contained example addon shutting down...")
        print(f"[{self.addon_id}] Total interactions during session: {self.interaction_count}")


# Auto-instantiate the addon (this triggers registration)
self_contained_example = SelfContainedExampleAddon()
