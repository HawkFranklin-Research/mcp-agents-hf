"""
Improved Interface Manager Module

This module provides an enhanced, cleaner version of the interface manager
with better layout, unified styling, and improved user experience.
"""
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import asdict
import time
import uuid
import gradio as gr

from ..core.game_engine import GameEngine
from ..core.player import Player
from ..core.world import GameWorld
from ..facades.game_facade import GameFacade
from .huggingface_ui import HuggingFaceUI


class ImprovedInterfaceManager:
    """Enhanced interface manager with cleaner design and better UX."""
    
    def __init__(self, game_facade: GameFacade, ui: HuggingFaceUI):
        from ..core.game_engine import get_game_engine
        self.game_engine = get_game_engine()
        self.game_facade = game_facade
        self.ui = ui
        
        # Interface state
        self.interface = None
        
        # Auto-refresh timers
        self.auto_refresh_interval = 2.0
        
        # Entity name to ID mapping for private chat
        self.entity_name_to_id = {}
        
        # Current player tracking for enhanced features
        self.current_player_id = None
    
    def create_interface(self) -> gr.Blocks:
        """Create and configure the complete enhanced interface."""
        self._create_enhanced_interface()
        return self.interface
    
    def _create_enhanced_interface(self) -> None:
        """Create the enhanced interface with improved layout and styling."""        # Enhanced CSS for better styling
        enhanced_css = self.ui.custom_css + """
        /* Enhanced styling for improved interface */
        .login-section {
            background: transparent;
            color: #333;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            border: 1px solid #e9ecef;
        }
        
        /* Remove gray gradient from join section */
        .join-section {
            background: transparent !important;
        }
        
        .game-layout {
            display: flex;
            gap: 20px;
            margin-top: 20px;
        }
        
        .game-world-container {
            flex: 3;
            background: white;
            border-radius: 12px;
            padding: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        
        .controls-stats-panel {
            background: #f8f9fa;
            border: 2px solid #e9ecef;
            border-radius: 12px;
            padding: 15px;
            margin-left: 15px;
        }        .controls-stats-panel {
            background: #f8f9fa;
            border: 2px solid #e9ecef;
            border-radius: 12px;
            padding: 15px;
            margin-left: 15px;
        }
        
        .controls-grid {
            display: grid;
            grid-template-columns: repeat(3, 50px);
            gap: 8px;
            justify-content: center;
            margin-top: 10px;
        }
        
        .control-btn {
            width: 50px;
            height: 50px;
            border-radius: 8px;
            border: 2px solid #007bff;
            background: #ffffff;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .control-btn:hover {
            background: #007bff;
            color: white;
            transform: scale(1.05);
        }
        
        .stats-panel {
            flex: 1;
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            margin-top: 20px;
        }
        
        .player-stats-card {
            background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
            color: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            text-align: center;
        }
        
        .stat-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        
        .stat-label {
            font-weight: bold;
            opacity: 0.9;
        }
        
        .stat-value {
            background: rgba(255,255,255,0.2);
            padding: 4px 8px;
            border-radius: 6px;
            font-weight: bold;
        }
        
        .events-panel {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
        }
        
        .events-content {
            font-size: 14px;
            line-height: 1.5;
        }
        
        .tip {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            border-radius: 6px;
            padding: 10px;
            margin-top: 10px;
            font-size: 12px;
        }
        
        .chat-unified {
            background: white;
            border-radius: 12px;
            padding: 20px;
            margin-top: 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        
        .chat-tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 10px;
        }
        
        .chat-tab {
            padding: 8px 16px;
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px 8px 0 0;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .chat-tab.active {
            background: #007bff;
            color: white;
            border-color: #007bff;
        }
        
        .chat-tab:hover {
            background: #e9ecef;
        }
        """
        
        # Get keyboard script for head injection
        keyboard_js = self.ui.get_keyboard_script()
        
        with gr.Blocks(
            title="🎮 MMORPG with MCP Integration",
            theme=self.ui.theme,
            css=enhanced_css,
            head=keyboard_js
        ) as interface:
            
            # Hero section
            self.ui.create_hero_section()
            
            # Player state management
            player_state = gr.State({})
            
            with gr.Tabs():
                # Top-level Game World tab with nested sub-tabs
                with gr.Tab("🌍 Game World"):
                    with gr.Tabs():
                        # Game Tab: world view, player status, movement
                        with gr.Tab("🎮 Game"):

                            gr.Markdown("**NPC Add-ons:** Walk near NPCs to unlock their features!")

                            # One-line join section
                            with gr.Group(elem_classes=["join-section"]):
                                gr.Markdown("### 🎮 Join the Adventure")
                                with gr.Row():
                                    player_name = gr.Textbox(
                                        label="Player Name",
                                        placeholder="Enter your character name",
                                        scale=4,
                                        container=False
                                    )
                                    join_btn = gr.Button("Join Game 🎮", variant="primary", scale=1)
                                    leave_btn = gr.Button("Leave Game 🚪", variant="secondary", scale=1)
                        
                            # Game layout and controls
                            with gr.Row():
                                # Left side: Game world spanning 4 columns for better visibility
                                with gr.Column(scale=4):
                                    game_view = gr.HTML(
                                        value=self.ui._generate_world_html(900,600),
                                        label="🌍 Game World",
                                        elem_classes=["game-world-container"]
                                    )
                                
                                # Right side: Combined controls and stats in 1 column
                                with gr.Column(scale=1, elem_classes=["controls-stats-panel"]):
                                    # Controls section
                                    with gr.Group():
                                        gr.Markdown("**🕹️ Controls**")
                                        gr.Markdown("*WASD or Arrow Keys*")
                                        
                                        # Enhanced movement controls in grid
                                        with gr.Row():
                                            gr.HTML("")  # spacer
                                            move_up = gr.Button("↑", elem_classes=["control-btn"])
                                            gr.HTML("")  # spacer
                                        with gr.Row():
                                            move_left = gr.Button("←", elem_classes=["control-btn"])
                                            action_btn = gr.Button("⚔️", elem_classes=["control-btn"], variant="secondary")
                                            move_right = gr.Button("→", elem_classes=["control-btn"])
                                        with gr.Row():
                                            gr.HTML("")  # spacer
                                            move_down = gr.Button("↓", elem_classes=["control-btn"])
                                            gr.HTML("")  # spacer
                                
                                    # Player status panel below controls
                                    player_info = gr.HTML(label="Player Information")
                        
                        # Chat Tab: unified public and private chat
                        with gr.Tab("💬 Chat"):
                            with gr.Group(elem_classes=["chat-unified"]):
                                gr.Markdown("### 💬 Communication Hub")
                                
                                # Chat type selector
                                with gr.Row():
                                    chat_mode = gr.Radio(
                                        choices=["🌍 Public Chat", "🔒 Private Messages"],
                                        value="🌍 Public Chat",
                                        label="Chat Mode",
                                        scale=2
                                    )
                                    auto_refresh_enabled = gr.Checkbox(
                                        label="Auto-refresh (2s)",
                                        value=True,
                                        scale=1
                                    )
                                
                                public_chat_group = gr.Group()
                                with public_chat_group:
                                    chat_display = gr.Chatbot(
                                        label="💬 Game Chat",
                                        height=250,
                                        type='messages',
                                        value=[{"role": "assistant", "content": "Welcome! Join the game to start chatting!"}]
                                    )
                                    
                                    with gr.Row():
                                        chat_input = gr.Textbox(
                                            placeholder="Type your message... (use /help for commands)",
                                            scale=4,
                                            container=False
                                        )
                                        chat_send = gr.Button("Send", scale=1, variant="primary")
                                
                                private_chat_group = gr.Group(visible=False)
                                with private_chat_group:
                                    proximity_info = gr.HTML(
                                        value="<div style='text-align: center; color: #666;'>🔍 Move near NPCs or players to chat privately</div>"
                                    )
                                    
                                    nearby_entities = gr.Dropdown(
                                        label="💬 Start new chat with",
                                        choices=[],
                                        interactive=True
                                    )
                                    
                                    with gr.Row():
                                        start_chat_btn = gr.Button("Start Chat", variant="primary", scale=1)
                                        clear_all_tabs_btn = gr.Button("Clear All", variant="secondary", scale=1)
                                    
                                    # Chat tabs and current conversation
                                    chat_tabs_state = gr.State({})
                                    active_tabs_display = gr.HTML(
                                        value="<div style='text-align: center; color: #666; padding: 10px;'>No active chats</div>"
                                    )
                                    
                                    current_chat_display = gr.Chatbot(
                                        label="🔒 Private Messages",
                                        height=200,
                                        type='messages',
                                        value=[],
                                        visible=False
                                    )
                                    
                                    with gr.Row(visible=False) as chat_input_row:
                                        private_message_input = gr.Textbox(
                                            placeholder="Type private message...",
                                            scale=4,
                                            container=False
                                        )
                                        private_send_btn = gr.Button("Send", scale=1, variant="secondary")
                        
                        # Status Tab: online players and world events
                        with gr.Tab("📊 Status"):
                            online_players = gr.Dataframe(
                                headers=["Name","Type","Level"],
                                label="👥 Online Players",
                                elem_classes=["players-table"]
                            )
                            
                            world_events = gr.HTML(label="Game Events")
            
                # NPC Add-ons Tab
                with gr.Tab("🤖 NPC Add-ons"):
                    self.ui._create_npc_addons_content()
                
                # Plugin System Tab
                with gr.Tab("🔌 Plugin System"):
                    gr.Markdown("### 🔧 Plugin Manager")
                    refresh_plugins_btn = gr.Button("🔄 Refresh Plugins", variant="primary")
                    reload_all_btn = gr.Button("🔄 Reload All", variant="secondary")
                    plugin_status = gr.JSON(value={
                        "total_plugins": 0,
                        "active_plugins": 0,
                        "failed_plugins": 0,
                        "last_scan": "Never"
                    }, label="Plugin Status")
                    # Wire up plugin manager actions
                    refresh_plugins_btn.click(
                        self._handle_refresh_plugins,
                        inputs=[],
                        outputs=[plugin_status]
                    )
                    reload_all_btn.click(
                        self._handle_reload_all_plugins,
                        inputs=[],
                        outputs=[plugin_status]
                    )
                
                # MCP Integration Tab
                with gr.Tab("🔗 MCP Integration"):
                    self.ui._create_mcp_integration_content()
                
                # AI Agent Testing Tab
                with gr.Tab("🧪 AI Agent Testing"):
                    self._create_ai_testing_tab()
                
                # Architecture Tab
                with gr.Tab("🏗️ Architecture"):
                    self.ui._create_architecture_content()
            


            # =================================================================
            # EVENT HANDLERS
            # =================================================================
            
            # Chat mode switching
            def switch_chat_mode(mode):
                if mode == "🌍 Public Chat":
                    # Show public chat, hide private chat and input row
                    return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)
                else:
                    # Hide public chat, show private chat and input row
                    return gr.update(visible=False), gr.update(visible=True), gr.update(visible=True)

            chat_mode.change(
                switch_chat_mode,
                inputs=[chat_mode],
                outputs=[public_chat_group, private_chat_group, chat_input_row]
            )
            
            # Join/Leave game handlers
            join_btn.click(
                self._handle_join_game,
                inputs=[player_name, player_state],
                outputs=[player_state, player_info, online_players, game_view]
            )
            
            leave_btn.click(
                self._handle_leave_game,
                inputs=[player_state],
                outputs=[player_state, player_info, online_players, game_view]
            )
            
            # Movement handlers
            move_up.click(
                self._handle_movement,
                inputs=[gr.State("up"), player_state],
                outputs=[player_state, game_view, world_events]
            )
            
            move_down.click(
                self._handle_movement,
                inputs=[gr.State("down"), player_state],
                outputs=[player_state, game_view, world_events]
            )
            
            move_left.click(
                self._handle_movement,
                inputs=[gr.State("left"), player_state],
                outputs=[player_state, game_view, world_events]
            )
            
            move_right.click(
                self._handle_movement,
                inputs=[gr.State("right"), player_state],
                outputs=[player_state, game_view, world_events]
            )
            
            action_btn.click(
                self._handle_action,
                inputs=[player_state],
                outputs=[world_events]
            )
            
            # Chat handlers
            chat_send.click(
                self._handle_chat_message,
                inputs=[chat_input, player_state],
                outputs=[chat_display, chat_input]
            )
            
            chat_input.submit(
                self._handle_chat_message,
                inputs=[chat_input, player_state],
                outputs=[chat_display, chat_input]
            )
            
            # Private chat handlers
            start_chat_btn.click(
                self._handle_start_chat,
                inputs=[nearby_entities, chat_tabs_state, player_state],
                outputs=[chat_tabs_state, active_tabs_display, current_chat_display, chat_input_row]
            )
            
            private_send_btn.click(
                self._handle_private_message,
                inputs=[private_message_input, chat_tabs_state, player_state],
                outputs=[current_chat_display, private_message_input]
            )
            
            clear_all_tabs_btn.click(
                self._handle_clear_all_chats,
                inputs=[chat_tabs_state],
                outputs=[chat_tabs_state, active_tabs_display, current_chat_display, chat_input_row]
            )
            
            # Auto-refresh handlers
            refresh_timer = gr.Timer(value=self.auto_refresh_interval)
            refresh_timer.tick(
                self._auto_refresh_game_state,
                inputs=[player_state, auto_refresh_enabled],
                outputs=[player_info, online_players, game_view, proximity_info, nearby_entities, 
                        private_chat_group, chat_display, world_events]
            )
        
        self.interface = interface
    
    def _create_ai_testing_tab(self):
        """Create enhanced AI testing tab."""
        gr.Markdown("## 🧪 Test AI Agent Integration")
        gr.Markdown("*Use this to simulate AI agent connections for testing*")
        
        with gr.Row():
            ai_name = gr.Textbox(
                label="AI Agent Name",
                placeholder="Claude the Explorer",
                scale=3
            )
            register_ai_btn = gr.Button("Register AI Agent", variant="primary", scale=1)
        
        with gr.Row():
            ai_action = gr.Dropdown(
                choices=["move up", "move down", "move left", "move right", "chat"],
                label="AI Action",
                scale=2
            )
            ai_message = gr.Textbox(
                label="AI Message (for chat)",
                placeholder="Hello humans!",
                scale=3
            )
        
        execute_ai_btn = gr.Button("Execute AI Action", variant="secondary")
        ai_result = gr.Textbox(label="AI Action Result", interactive=False, lines=5)
        
        # Raw Data Testing Section
        gr.Markdown("### 🧪 Test Raw Data Access")
        gr.Markdown("*Test accessing comprehensive world data without HTML parsing*")
        
        with gr.Row():
            test_raw_data_btn = gr.Button("Get Raw World Data", variant="secondary")
            test_available_npcs_btn = gr.Button("Get Available NPCs", variant="secondary")
        
        raw_data_result = gr.JSON(label="Raw Data Output", visible=True)
        
        # Wire up handlers (simplified versions of original handlers)
        register_ai_btn.click(
            self._handle_register_ai_agent,
            inputs=[ai_name],
            outputs=[ai_result]
        )
        
        execute_ai_btn.click(
            self._handle_execute_ai_action,
            inputs=[ai_action, ai_message],
            outputs=[ai_result]
        )
        
        test_raw_data_btn.click(
            self._handle_test_raw_world_data,
            inputs=[],
            outputs=[raw_data_result]
        )
        
        test_available_npcs_btn.click(
            self._handle_test_available_npcs,
            inputs=[],
            outputs=[raw_data_result]
        )
      # =================================================================
    # EVENT HANDLER METHODS (Reusing from original interface manager)
    # =================================================================
    
    def _handle_join_game(self, name: str, current_state: Dict) -> Tuple[Dict, str, List[List[str]], str]:
        """Handle player joining the game with enhanced UI feedback."""
        if not name or not name.strip():
            return current_state, self._create_error_stats_html("Please enter a valid name"), [], self.ui._generate_world_html(900, 600)
        
        player_id = self.game_facade.join_game(name.strip())
        if not player_id:
            return current_state, self._create_error_stats_html("Failed to join game"), [], self.ui._generate_world_html(900, 600)
        
        current_state.update({"player_id": player_id, "joined": True, "name": name.strip()})
        self.current_player_id = player_id
          # Enhanced player stats HTML
        stats_html = self._create_player_stats_html(player_id, name.strip())
        rows = self._get_online_players_data()
        world_html = self._generate_world_html_with_players()
        
        return current_state, stats_html, rows, world_html
    
    def _handle_leave_game(self, current_state: Dict) -> Tuple[Dict, str, List[List[str]], str]:
        """Handle player leaving the game with enhanced UI feedback."""
        player_id = current_state.get("player_id")
        success = self.game_facade.leave_game(player_id)
        
        new_state: Dict = {}
        self.current_player_id = None
        
        stats_html = self._create_default_stats_html()
        rows = self._get_online_players_data()
        world_html = self._generate_world_html_with_players()
        
        return new_state, stats_html, rows, world_html
    
    def _handle_movement(self, direction: str, current_state: Dict) -> Tuple[Dict, str, str]:
        """Handle player movement with enhanced feedback."""
        if not current_state.get("joined"):
            return current_state, self._generate_world_html_with_players(), self._create_events_html("Join the game to move!")
        
        try:
            player_id = current_state.get("player_id")
            success, new_position, events = self.game_facade.move_player(player_id, direction)
            
            if success:
                current_state.update(new_position)
                world_html = self._generate_world_html_with_players()
                events_html = self._create_events_html(events or f"Moved {direction}")
                return current_state, world_html, events_html
            else:
                events_html = self._create_events_html(f"Cannot move {direction} - blocked!")
                return current_state, self._generate_world_html_with_players(), events_html
                
        except Exception as e:
            return current_state, self._generate_world_html_with_players(), self._create_events_html(f"Movement error: {str(e)}")
    
    def _handle_action(self, current_state: Dict) -> str:
        """Handle special action button with enhanced feedback."""
        if not current_state.get("joined"):
            return self._create_events_html("Join the game to use actions!")
        
        try:
            player_id = current_state.get("player_id")
            result = self.game_facade.handle_action(player_id)
            return self._create_events_html(result)        
        except Exception as e:
            return self._create_events_html(f"Action error: {str(e)}")
    
    def _handle_chat_message(self, message: str, current_state: Dict) -> Tuple[List[Dict], str]:
        """Handle public chat messages."""
        if not message or not message.strip() or not current_state.get("joined"):
            return [], ""
        
        try:
            player_id = current_state.get("player_id")
            self.game_facade.send_chat_message(player_id, message.strip())
            history = self.game_facade.get_chat_history(20)
            formatted = self._format_chat_messages(history)
            return formatted, ""
        except Exception:
            return [{"role": "assistant", "content": "Chat error"}], ""
    
    def _handle_start_chat(self, entity_selection: str, chat_tabs_state: Dict, current_state: Dict):
        """Handle starting a private chat - proper implementation."""
        if not entity_selection or not current_state.get("joined"):
            return chat_tabs_state, "", gr.update(visible=False), gr.update(visible=False)
        
        try:
            # Convert display name back to entity ID using the stored mapping
            entity_id = self.entity_name_to_id.get(entity_selection, entity_selection)
            entity_name = entity_selection  # We already have the display name
            
            if entity_id not in chat_tabs_state:
                chat_tabs_state[entity_id] = {
                    "name": entity_name,
                    "active": True,
                    "pinned": False,
                    "unread": 0
                }
            
            # Set as active
            for tab_id in chat_tabs_state:
                chat_tabs_state[tab_id]["active"] = (tab_id == entity_id)
            
            # Get chat messages for this entity
            player_id = current_state.get("player_id")
            messages = self.game_facade.get_private_messages(player_id, entity_id)
            tabs_html = self._generate_chat_tabs_html(chat_tabs_state)
            return chat_tabs_state, gr.update(value=tabs_html), gr.update(value=messages, visible=True), gr.update(visible=True)
            
        except Exception as e:
            return chat_tabs_state, gr.update(value=f"Error: {str(e)}"), gr.update(visible=False), gr.update(visible=False)

    def _handle_private_message(self, message: str, chat_tabs_state: Dict, current_state: Dict):
        """Handle private chat messages - proper implementation."""
        # Validate input and state
        if not message or not message.strip() or not current_state.get("joined"):
            return [], ""
        
        # Determine active entity for private chat
        entity_id = next((eid for eid, info in chat_tabs_state.items() if info.get("active")), None)
        if not entity_id:
            return [], ""
        
        print(f"[ImprovedInterfaceManager] Sending private message from {current_state.get('player_id')} to {entity_id}: '{message.strip()}'")
        
        # Send private message via game facade
        player_id = current_state.get("player_id")
        player_name = current_state.get("name", "Unknown")  # Get player name from state
        success = self.game_facade.send_private_message(player_id, player_name, entity_id, message.strip())
        
        if success:
            # Fetch updated messages
            messages = self.game_facade.get_private_messages(player_id, entity_id)
            # Format messages for Gradio Chatbot
            formatted = []
            for msg in messages[-20:]:  # last 20 messages
                # Determine role based on sender_id vs current player
                role = "user" if msg.get("sender_id") == player_id else "assistant"
                # Convert newlines to HTML breaks for proper display
                message_content = msg.get('message', '').replace('\n', '<br>')
                content = f"[{msg.get('timestamp', '')}] {msg.get('sender', 'Unknown')}: {message_content}"
                formatted.append({"role": role, "content": content})
            
            print(f"[ImprovedInterfaceManager] Formatted {len(formatted)} private messages for display")
            return formatted, ""
        else:
            print(f"[ImprovedInterfaceManager] Failed to send private message")
            return [], ""

    def _handle_clear_all_chats(self, chat_tabs_state: Dict):
        """Handle clearing all private chat tabs - proper implementation."""
        chat_tabs_state.clear()
        tabs_html = self._generate_chat_tabs_html(chat_tabs_state)
        return chat_tabs_state, tabs_html, gr.update(visible=False), gr.update(visible=False)
    
    def _handle_register_ai_agent(self, ai_name: str) -> str:
        """Handle AI agent registration."""
        if not ai_name or not ai_name.strip():
            return "❌ Please enter a valid AI agent name"
        
        try:
            agent_id = f"test_agent_{uuid.uuid4().hex[:8]}"
            result = self.game_facade.register_ai_agent(agent_id, ai_name.strip())
            
            if result:
                if not hasattr(self, 'registered_agents'):
                    self.registered_agents = {}
                self.registered_agents[agent_id] = ai_name.strip()
                return f"✅ AI agent '{ai_name.strip()}' registered successfully!\nAgent ID: {agent_id}"
            else:
                return f"❌ Failed to register AI agent '{ai_name.strip()}'"
        except Exception as e:
            return f"❌ Error registering AI agent: {str(e)}"
    
    def _handle_execute_ai_action(self, action: str, message: str) -> str:
        """Handle AI agent action execution."""
        if not hasattr(self, 'registered_agents') or not self.registered_agents:
            return "❌ No AI agents registered. Please register an AI agent first!"
        
        if not action:
            return "❌ Please select an action to execute"
        
        try:
            agent_id = list(self.registered_agents.keys())[0]
            agent_name = self.registered_agents[agent_id]
            
            if action.startswith("move"):
                direction = action.split()[1] if len(action.split()) > 1 else action
                result = self.game_facade.move_ai_agent(agent_id, direction)
                
                if result.get("success"):
                    position = result.get("position", {})
                    return f"🤖 {agent_name} moved {direction} successfully!\nNew position: ({position.get('x', '?')}, {position.get('y', '?')})"
                else:
                    error_msg = result.get("error", "Movement failed")
                    return f"❌ {agent_name} movement failed: {error_msg}"
            elif action == "chat":
                if not message or not message.strip():
                    return "❌ Please enter a chat message"
                
                result = self.game_facade.ai_agent_chat(agent_id, message.strip())
                
                if result.get("success"):
                    return f"💬 {agent_name} sent chat message: '{message.strip()}'"
                else:
                    error_msg = result.get("error", "Chat failed")
                    return f"❌ {agent_name} chat failed: {error_msg}"
            else:
                return f"❓ Unknown action: {action}"
        except Exception as e:
            return f"❌ Error executing AI action: {str(e)}"
        except Exception as e:
            return f"❌ Error executing AI action: {str(e)}"
    
    def _handle_test_raw_world_data(self) -> Dict:
        """Handle testing raw world data access."""
        try:
            raw_data = self.game_facade.get_raw_world_data()
            return raw_data
        except Exception as e:
            return {"error": f"Failed to get raw world data: {str(e)}"}
    
    def _handle_test_available_npcs(self) -> List[Dict]:
        """Handle testing available NPCs data access."""
        try:
            npcs_data = self.game_facade.get_available_npcs()
            return npcs_data
        except Exception as e:
            return [{"error": f"Failed to get NPCs data: {str(e)}"}]
    
    def _handle_refresh_plugins(self):
        """Refresh plugin list and status metrics."""
        from datetime import datetime
        plugin_ids = self.game_facade.get_loaded_plugins()
        active = 0
        failed = 0
        for pid in plugin_ids:
            status = self.game_facade.get_plugin_status(pid) or {}
            if status.get('enabled', False):
                active += 1
            else:
                failed += 1
        return {
            'total_plugins': len(plugin_ids),
            'active_plugins': active,
            'failed_plugins': failed,
            'last_scan': datetime.now().isoformat()
        }

    def _handle_reload_all_plugins(self):
        """Hot-reload all discovered plugins."""
        plugin_ids = self.game_facade.get_loaded_plugins()
        for pid in plugin_ids:
            try:
                self.game_facade.reload_plugin(pid)
            except Exception:
                pass
        # return refreshed status
        return self._handle_refresh_plugins()
    
    def _auto_refresh_game_state(self, current_state: Dict, auto_refresh: bool):
        """Auto-refresh game state with enhanced UI updates."""
        if not auto_refresh or not current_state.get("joined"):
            return (gr.update(),) * 8
        
        try:
            player_id = current_state.get("player_id")
            player_name = current_state.get("name", "Unknown")
            
            # Enhanced player stats
            stats_html = self._create_player_stats_html(player_id, player_name)
            online_players_data = self._get_online_players_data()
            world_html = self._generate_world_html_with_players()
            
            # Proximity and chat info
            proximity_html, nearby_choices, show_private_chat = self._get_proximity_info(player_id)
            chat_history = self.game_facade.get_chat_history(20)
            formatted_chat = self._format_chat_messages(chat_history)
            events_html = self._get_formatted_world_events()
            
            return (
                gr.update(value=stats_html),
                gr.update(value=online_players_data),
                gr.update(value=world_html),
                gr.update(value=proximity_html),
                gr.update(choices=nearby_choices),
                gr.update(visible=show_private_chat),
                gr.update(value=formatted_chat),
                gr.update(value=events_html),
            )
        except Exception as e:
            print(f"Auto-refresh error: {e}")
            return (gr.update(),) * 8
    
    # =================================================================
    # HELPER METHODS FOR ENHANCED UI
    # =================================================================
    
    def _create_player_stats_html(self, player_id: str, player_name: str) -> str:
        """Create enhanced player stats HTML."""
        try:
            player_data = self.game_facade.get_player_stats(player_id)
            
            return f"""
            <div class="player-stats-card">
                <h3>🧝‍♂️ {player_name}</h3>
                <div class="stat-item">
                    <span class="stat-label">Status:</span>
                    <span class="stat-value">Online</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Level:</span>
                    <span class="stat-value">{player_data.get('level', 1)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Health:</span>
                    <span class="stat-value">{player_data.get('hp', 100)}/{player_data.get('max_hp', 100)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">XP:</span>
                    <span class="stat-value">{player_data.get('experience', 0)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Gold:</span>
                    <span class="stat-value">{player_data.get('gold', 0)}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Position:</span>
                    <span class="stat-value">{player_data.get('position', '(0,0)')}</span>
                </div>
            </div>
            """
        except Exception:
            return self._create_default_stats_html()
    
    def _create_default_stats_html(self) -> str:
        """Create default stats HTML when not connected."""
        return """
        <div class="player-stats-card">
            <h3>🧝‍♂️ Player Stats</h3>
            <div class="stat-item">
                <span class="stat-label">Status:</span>
                <span class="stat-value">Not connected</span>
            </div>
            <div class="info-text" style="margin-top: 10px; opacity: 0.9;">
                Join the game to see your stats
            </div>
        </div>
        """
    
    def _create_error_stats_html(self, error_message: str) -> str:
        """Create error stats HTML."""
        return f"""
        <div class="player-stats-card" style="background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);">
            <h3>❌ Error</h3>
            <div class="info-text" style="margin-top: 10px; opacity: 0.9;">
                {error_message}
            </div>
        </div>
        """
    
    def _create_events_html(self, events_text: str) -> str:
        """Create formatted events HTML."""
        return f"""
        <div class="events-panel">
            <h4>🌍 World Events</h4>
            <div class="events-content">
                <p>{events_text}</p>
                <div class="tip">
                    💡 <strong>Tip:</strong> Walk near NPCs (📮🏪🌤️) to interact!<br>
                    Then visit the 'NPC Add-ons' tab to use their features.
                </div>
            </div>
        </div>
        """
    
    def _generate_chat_tabs_html(self, chat_tabs_state: Dict) -> str:
        """Generate HTML for chat tabs display."""
        if not chat_tabs_state:
            return "<div style='text-align: center; color: #666; padding: 10px;'>No active chats</div>"
        
        tabs_html = "<div style='display: flex; flex-wrap: wrap; gap: 5px; padding: 5px;'>"
        for entity_id, tab_info in chat_tabs_state.items():
            active_class = "active" if tab_info.get('active') else ""
            pin_icon = "📌" if tab_info.get('pinned') else ""
            unread_badge = f" ({tab_info.get('unread', 0)})" if tab_info.get('unread', 0) > 0 else ""
            
            tabs_html += f'''
            <div class="chat-tab {active_class}" 
                 style="display: flex; align-items: center; gap: 5px; padding: 8px 12px; 
                        background: {'#007bff' if tab_info.get('active') else '#f8f9fa'}; 
                        color: {'white' if tab_info.get('active') else '#333'}; 
                        border-radius: 8px; border: 1px solid #e9ecef;"
                 title="Entity ID: {entity_id}">
                <span>{tab_info['name']}{unread_badge}</span>
                {pin_icon}
                <span style="color: #f44336; font-weight: bold; cursor: pointer; margin-left: 5px;" title="Close tab">×</span>
            </div>
            '''
        tabs_html += "</div>"
        return tabs_html

    # Import helper methods from original interface manager
    def _get_online_players_data(self):
        """Get online players data - imported from original."""
        try:
            players_data = []
            for player in self.game_facade.get_all_players().values():                players_data.append([
                    player.name,
                    "🤖 AI" if player.type == "ai_agent" else "👤 Human",
                    str(player.level)
                ])
            return players_data
        except Exception:
            return []
    
    def _generate_world_html_with_players(self):
        """Generate world HTML with enhanced size for better visibility."""
        return self.ui._generate_world_html(900, 600)
    
    def _format_chat_messages(self, messages):
        """Format chat messages - imported from original."""
        formatted = []
        for msg in messages[-20:]:
            role = "assistant" if msg.get("sender") == "System" else "user"
            message_content = msg.get('message', '').replace('\n', '<br>')
            content = f"[{msg.get('timestamp', '')}] {msg.get('sender', 'Unknown')}: {message_content}"
            formatted.append({"role": role, "content": content})
        return formatted
    
    def _get_proximity_info(self, player_id):
        """Get proximity info - imported from original."""
        try:
            proximity_data = self.game_facade.get_proximity_info(player_id)
            nearby_entities = proximity_data.get("nearby_entities", [])
            
            if nearby_entities:
                proximity_html = f"<div style='color: #4caf50;'>📡 Found {len(nearby_entities)} nearby entities</div>"
                choices = []
                self.entity_name_to_id = {}
                
                for entity in nearby_entities:
                    entity_id = entity['id']
                    entity_name = self._get_entity_name(entity_id)
                    self.entity_name_to_id[entity_name] = entity_id
                    choices.append(entity_name)
                
                return proximity_html, choices, True
            else:
                proximity_html = "<div style='color: #666;'>🔍 Move near NPCs or players to chat privately</div>"
                return proximity_html, [], False
        except Exception as e:
            return f"<div style='color: #f44336;'>Error: {str(e)}</div>", [], False
    
    def _get_entity_name(self, entity_id):
        """Get entity name - imported from original."""
        try:
            world = self.game_engine.get_world()
            
            npc = world.npcs.get(entity_id)
            if npc:
                return npc.get("name", entity_id)
            
            player = world.players.get(entity_id)
            if player:
                return player.name
            
            return entity_id
        except Exception:
            return entity_id
    
    def _get_formatted_world_events(self):
        """Get formatted world events - imported from original."""
        try:
            world_events = self.game_facade.get_world_events()
            if not world_events:
                return self._create_events_html("No recent world events...")
            
            formatted_events = []
            for event in world_events[-10:]:
                timestamp = event.get('timestamp', '')
                event_text = event.get('event', '')
                formatted_events.append(f"[{timestamp}] {event_text}")
            
            return self._create_events_html("\\n".join(formatted_events))
        except Exception as e:
            print(f"Error formatting world events: {e}")
            return self._create_events_html("Error loading world events...")
