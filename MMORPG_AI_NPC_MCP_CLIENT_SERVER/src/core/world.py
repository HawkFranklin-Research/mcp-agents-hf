"""
Game World Model

This module contains the GameWorld class that manages the game state,
players, NPCs, and world events.
"""

import time
import threading
from typing import Dict, List, Any, Optional
from dataclasses import asdict

from .player import Player


class GameWorld:
    """
    Central game world state manager.
    
    Manages players, NPCs, chat messages, and world events.
    Thread-safe operations using RLock.
    """
    
    def __init__(self):
        self.players: Dict[str, Player] = {}
        self.npcs: Dict[str, Dict] = self._initialize_npcs()        # Tree positions for collision detection (matching UI)
        self.trees = [
            {'x':150,'y':100}, {'x':300,'y':200}, {'x':350,'y':150},
            {'x':200,'y':300}, {'x':100,'y':250}, {'x':400,'y':320}
        ]
        self.chat_messages: List[Dict] = []
        self.world_events: List[Dict] = []
        self.addon_npcs: Dict[str, Any] = {}  # NPCAddon instances
        self._lock = threading.RLock()  # Thread-safe operations        # World configuration
        self.max_players = 20
        self.world_width = 800
        self.world_height = 600
        self.chat_history_limit = 50
        
        # Movement configuration (scale with world size)
        self.movement_step = min(self.world_width, self.world_height) // 20  # 25px for 500x400 world
        self.player_size = self.movement_step  # Player collision radius
        self.tree_collision_radius = self.movement_step + 5  # Tree collision radius
        
        # Add initial system message
        self.add_chat_message("System", "🎮 Game server started!")
    
    def _initialize_npcs(self) -> Dict[str, Dict]:
        """Initialize the default NPCs in the world."""
        return {
 """            'donald': {
                'id': 'donald',
                'name': 'Donald the Trader',
                'x': 250, 'y': 100,
                'char': '💼',
                'type': 'trader',
                'personality': 'donald'
            },
            'read2burn_mailbox': {
                'id': 'read2burn_mailbox',
                'name': 'Secure Mailbox',
                'x': 200, 'y': 150,
                'char': '📮',
                'type': 'addon'
            }, 
            'merchant': {
                'id': 'merchant',
                'name': 'Tom the Trader',
                'x': 300, 'y': 200,
                'char': '🏪',
                'type': 'basic'            },
            'example_merchant': {
                'id': 'example_merchant',
                'name': 'Example Merchant',
                'x': 350, 'y': 250,
                'char': '🏪',
                'type': 'addon'
            }, """
            'scholar': {
                'id': 'scholar',
                'name': 'Professor Wise',
                'x': 100, 'y': 100,
                'char': '📚',
                'type': 'learning',
                'personality': 'wise_teacher'
            },
"""             'jester': {
                'id': 'jester',
                'name': 'Funny Pete',
                'x': 400, 'y': 100,
                'char': '🃏',
                'type': 'entertainment',
                'personality': 'comedian'
            }, """
            'warrior': {
                'id': 'warrior',
                'name': 'Captain Steel',
                'x': 350, 'y': 350,
                'char': '⚔️',
                'type': 'combat',
                'personality': 'tough_trainer'
            },
"""             'healer': {
                'id': 'healer',
                'name': 'Sister Grace',
                'x': 50, 'y': 250,
                'char': '💚',
                'type': 'healing',
                'personality': 'gentle_healer'
            }, """
            'wanderer': {
                'id': 'wanderer',
                'name': 'Roaming Rick',
                'x': 200, 'y': 200,
                'char': '🚶',
                'type': 'moving',
                'personality': 'traveler',
                'movement': {
                    'speed': 2,
                    'direction_x': 1,
                    'direction_y': 1,
                    'last_move': time.time()
                }
            },
            'sage': {
                'id': 'sage',
                'name': 'Ancient Sage',
                'x': 450, 'y': 250,
                'char': '🧙',
                'type': 'magic',
                'personality': 'mystical_sage'
            }
        }

    # Player Management
    def add_player(self, player: Player) -> bool:
        """Add a player to the world."""
        print(f"[GameWorld.add_player] Adding {player.name}")
        with self._lock:
            if len(self.players) >= self.max_players:
                return False
            self.players[player.id] = player
            self.add_chat_message("System", f"🎮 {player.name} ({player.type}) joined the game!")
            print(f"[GameWorld] Player {player.name} added. Total players: {len(self.players)}")
            return True
    
    def remove_player(self, player_id: str) -> bool:
        """Remove a player from the world."""
        with self._lock:
            if player_id in self.players:
                player = self.players[player_id]
                self.add_chat_message("System", f"👋 {player.name} left the game!")
                del self.players[player_id]
                return True
            return False

    def get_player(self, player_id: str) -> Optional[Player]:
        """Get a player by ID."""
        with self._lock:
            return self.players.get(player_id)

    def get_all_players(self) -> Dict[str, Player]:
        """Get all players (thread-safe copy)."""
        with self._lock:
            return self.players.copy()

    # Movement and Positioning
    def move_player(self, player_id: str, direction: str) -> bool:
        """Move a player in the specified direction."""
        with self._lock:
            if player_id not in self.players:
                return False
            player = self.players[player_id]
            old_x, old_y = player.x, player.y            # Determine candidate new position without moving
            new_x, new_y = player.x, player.y
            if direction == "up":
                new_y = max(0, player.y - self.movement_step)
            elif direction == "down":
                new_y = min(self.world_height, player.y + self.movement_step)
            elif direction == "left":
                new_x = max(0, player.x - self.movement_step)
            elif direction == "right":
                new_x = min(self.world_width, player.x + self.movement_step)
            
            # Check tree collision
            for tree in self.trees:
                if abs(new_x - tree['x']) < self.tree_collision_radius and abs(new_y - tree['y']) < self.tree_collision_radius:
                    # Collision: do not move
                    return False
            # Perform movement
            player.move_to(new_x, new_y)
            # Award experience and handle level-up
            if old_x != player.x or old_y != player.y:
                player.experience += 1
                if player.can_level_up():
                    player.level_up()
                    self.add_chat_message("System", f"🎉 {player.name} reached level {player.level}!")
                # Check for NPC proximity events
                self.check_npc_proximity(player_id)
                return True
            return False

    def check_npc_proximity(self, player_id: str):
        """Check if player is near any NPCs and trigger interactions."""
        player = self.players.get(player_id)
        if not player:
            return

        interaction_range = 50
        nearby_npcs = []
        
        for npc_id, npc_data in self.npcs.items():
            npc_x, npc_y = npc_data['x'], npc_data['y']
            distance = ((player.x - npc_x) ** 2 + (player.y - npc_y) ** 2) ** 0.5
            
            if distance <= interaction_range:
                nearby_npcs.append(npc_data['name'])
        
        if nearby_npcs:
            npc_list = ", ".join(nearby_npcs)
            self.add_world_event(f"🔍 {player.name} is near: {npc_list}")

    # Chat and Communication
    def add_chat_message(self, sender: str, message: str, message_type: str = "public", 
                        target: str = None, sender_id: str = None):
        """Add a chat message to the world."""
        with self._lock:
            chat_msg = {
                'sender': sender,
                'message': message,
                'timestamp': time.strftime("%H:%M:%S"),
                'id': len(self.chat_messages),
                'type': message_type,
                'target': target,
                'sender_id': sender_id
            }
            self.chat_messages.append(chat_msg)
            if len(self.chat_messages) > self.chat_history_limit:
                self.chat_messages = self.chat_messages[-self.chat_history_limit:]

    def get_chat_history(self, limit: int = None) -> List[Dict]:
        """Get chat message history."""
        with self._lock:
            if limit:
                return self.chat_messages[-limit:]
            return self.chat_messages.copy()

    def add_world_event(self, event: str):
        """Add a world event."""
        with self._lock:
            event_data = {
                'event': event,
                'timestamp': time.strftime("%H:%M:%S"),
                'id': len(self.world_events)
            }
            self.world_events.append(event_data)
            if len(self.world_events) > 20:  # Keep last 20 events
                self.world_events = self.world_events[-20:]

    def get_world_events(self) -> List[Dict]:
        """Get world events history."""
        with self._lock:
            return self.world_events.copy()

    # NPC Management
    def add_npc(self, npc_id: str, npc_data: Dict):
        """Add an NPC to the world."""
        with self._lock:
            self.npcs[npc_id] = npc_data

    def get_npc(self, npc_id: str) -> Optional[Dict]:
        """Get NPC data by ID."""
        with self._lock:
            return self.npcs.get(npc_id)

    def get_all_npcs(self) -> Dict[str, Dict]:
        """Get all NPCs."""
        with self._lock:
            return self.npcs.copy()

    # Utility Methods
    def get_world_state(self) -> Dict:
        """Get the complete world state for debugging/monitoring."""
        with self._lock:
            return {
                'players': {pid: asdict(player) for pid, player in self.players.items()},
                'npcs': self.npcs.copy(),
                'recent_chat': self.chat_messages[-10:],
                'recent_events': self.world_events[-5:],
                'stats': {
                    'total_players': len(self.players),
                    'total_npcs': len(self.npcs),
                    'total_messages': len(self.chat_messages),
                    'total_events': len(self.world_events)
                }
            }

    def cleanup_inactive_players(self, timeout_seconds: int = 300):
        """Remove players that have been inactive for too long."""
        with self._lock:
            inactive_players = [
                player_id for player_id, player in self.players.items()
                if not player.is_active(timeout_seconds)
            ]
            
            for player_id in inactive_players:
                self.remove_player(player_id)
            
            return len(inactive_players)
    
    def configure_world_dimensions(self, width: int, height: int):
        """Configure world dimensions and auto-calculate movement parameters."""
        self.world_width = width
        self.world_height = height
        
        # Recalculate movement parameters based on new dimensions
        self.movement_step = min(self.world_width, self.world_height) // 20
        self.player_size = self.movement_step
        self.tree_collision_radius = self.movement_step + 5
        
        print(f"[GameWorld] World configured: {width}x{height}, movement_step: {self.movement_step}")
