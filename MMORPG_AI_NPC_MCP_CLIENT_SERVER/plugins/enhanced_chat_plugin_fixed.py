"""
Enhanced Chat Plugin for MMORPG
Adds advanced chat features like emotes, channels, and chat commands
"""

from src.interfaces.plugin_interfaces import IChatPlugin, PluginMetadata, PluginType
from typing import Dict, List, Any, Optional
import re
import time

class EnhancedChatPlugin(IChatPlugin):
    """Plugin that enhances the chat system with emotes, channels, and commands."""
    
    def __init__(self):
        self._metadata = PluginMetadata(
            id="enhanced_chat",
            name="Enhanced Chat System",
            version="1.2.0",
            author="MMORPG Dev Team",
            description="Adds emotes, chat channels, and advanced chat commands",
            plugin_type=PluginType.SERVICE,
            dependencies=[],
            config={
                "enable_emotes": True,
                "enable_channels": True,
                "max_message_length": 500,
                "chat_cooldown": 1
            }
        )
        self._enabled = False
        self._chat_channels = {
            "global": {"name": "Global", "color": "#ffffff"},
            "trade": {"name": "Trade", "color": "#ffff00"},
            "help": {"name": "Help", "color": "#00ff00"},
            "guild": {"name": "Guild", "color": "#ff00ff"}
        }
        self._emotes = {
            ":smile:": "😊", ":laugh:": "😂", ":wink:": "😉", ":heart:": "❤️",
            ":thumbsup:": "👍", ":thumbsdown:": "👎", ":fire:": "🔥", ":star:": "⭐",
            ":wave:": "👋", ":clap:": "👏", ":cry:": "😢", ":angry:": "😠",
            ":surprised:": "😲", ":cool:": "😎", ":thinking:": "🤔", ":sleeping:": "😴"
        }
        self._player_cooldowns = {}
        
    @property
    def metadata(self) -> PluginMetadata:
        return self._metadata
    
    def initialize(self, context: Dict[str, Any]) -> bool:
        """Initialize the enhanced chat plugin."""
        try:
            self._config = self._metadata.config
            self._enabled = True
            print(f"💬 Enhanced Chat Plugin initialized with {len(self._emotes)} emotes and {len(self._chat_channels)} channels")
            return True
        except Exception as e:
            print(f"💬 Failed to initialize Enhanced Chat Plugin: {e}")
            return False
        
    def cleanup(self) -> None:
        """Clean up chat plugin resources."""
        self._enabled = False
        self._player_cooldowns.clear()
        print("💬 Enhanced Chat Plugin cleaned up")
    
    def is_enabled(self) -> bool:
        return self._enabled
    
    def process_message(self, player_id: str, message: str, channel: str = "global") -> Dict[str, Any]:
        """Process and enhance chat messages."""
        if not self._enabled:
            return {"original": message, "processed": message, "valid": True}
            
        result = {
            "original": message,
            "processed": message,
            "valid": True,
            "channel": channel,
            "error": None
        }
        
        # Check cooldown
        if not self._check_cooldown(player_id):
            result["valid"] = False
            result["error"] = "Please wait before sending another message"
            return result
        
        # Check message length
        max_length = self._config.get("max_message_length", 500)
        if len(message) > max_length:
            result["valid"] = False
            result["error"] = f"Message too long (max {max_length} characters)"
            return result
        
        # Process chat commands
        if message.startswith("/"):
            return self._process_chat_command(player_id, message, channel)
        
        # Process emotes
        if self._config.get("enable_emotes", True):
            result["processed"] = self._process_emotes(message)
        
        # Validate and set channel
        if self._config.get("enable_channels", True):
            if channel not in self._chat_channels:
                channel = "global"
            result["channel"] = channel
            result["channel_info"] = self._chat_channels[channel]
        
        # Update cooldown
        self._player_cooldowns[player_id] = time.time()
        
        return result
    
    def get_available_commands(self) -> List[Dict[str, str]]:
        """Get list of available chat commands."""
        if not self._enabled:
            return []
            
        commands = [
            {"command": "/emotes", "description": "Show available emotes"},
            {"command": "/channels", "description": "List available chat channels"},
            {"command": "/join <channel>", "description": "Join a chat channel"},
            {"command": "/who", "description": "List players in current channel"},
            {"command": "/time", "description": "Show current server time"},
            {"command": "/marketplace", "description": "View marketplace listings"},
            {"command": "/trade create <player> <items>", "description": "Create a trade offer"},
            {"command": "/trade accept <trade_id>", "description": "Accept a trade"},
            {"command": "/auction create <item> <price>", "description": "Create an auction"},
            {"command": "/help", "description": "Show this help message"}
        ]
        
        return commands
    
    def get_chat_channels(self) -> Dict[str, Dict[str, str]]:
        """Get available chat channels."""
        if not self._enabled or not self._config.get("enable_channels", True):
            return {"global": {"name": "Global", "color": "#ffffff"}}
            
        return self._chat_channels.copy()
    
    def get_emotes_list(self) -> Dict[str, str]:
        """Get available emotes."""
        if not self._enabled or not self._config.get("enable_emotes", True):
            return {}
            
        return self._emotes.copy()
    
    def _check_cooldown(self, player_id: str) -> bool:
        """Check if player is within chat cooldown."""
        cooldown = self._config.get("chat_cooldown", 1)
        if cooldown <= 0:
            return True
            
        last_message = self._player_cooldowns.get(player_id, 0)
        return time.time() - last_message >= cooldown
    
    def _process_emotes(self, message: str) -> str:
        """Replace emote codes with emojis."""
        processed = message
        for emote_code, emoji in self._emotes.items():
            processed = processed.replace(emote_code, emoji)
        return processed
    
    def _process_chat_command(self, player_id: str, message: str, channel: str) -> Dict[str, Any]:
        """Process chat commands."""
        parts = message.split()
        command = parts[0].lower()
        
        result = {
            "original": message,
            "processed": "",
            "valid": True,
            "channel": channel,
            "is_command": True,
            "command_response": ""
        }
        
        if command == "/emotes":
            emote_list = ", ".join(self._emotes.keys())
            result["command_response"] = f"Available emotes: {emote_list}"
            
        elif command == "/channels":
            channel_list = ", ".join([f"{k} ({v['name']})" for k, v in self._chat_channels.items()])
            result["command_response"] = f"Available channels: {channel_list}"
            
        elif command == "/join":
            if len(parts) > 1:
                target_channel = parts[1].lower()
                if target_channel in self._chat_channels:
                    result["channel"] = target_channel
                    result["command_response"] = f"Joined channel: {self._chat_channels[target_channel]['name']}"
                else:
                    result["command_response"] = f"Channel '{target_channel}' not found"
            else:
                result["command_response"] = "Usage: /join <channel>"
                
        elif command == "/who":
            result["command_response"] = "Player list functionality requires game integration"
            
        elif command == "/time":
            current_time = time.strftime("%H:%M:%S", time.localtime())
            result["command_response"] = f"Server time: {current_time}"
            
        elif command == "/marketplace":
            result["command_response"] = "🏪 **Marketplace**\n\nDemo listings:\n• Iron Sword - 100 gold (Seller: PlayerX)\n• Health Potion - 25 gold (Seller: PlayerY)\n• Magic Staff - 350 gold (Seller: PlayerZ)\n\nUse `/trade create <player> <items>` to start trading!"
            
        elif command == "/trade":
            if len(parts) > 1:
                action = parts[1].lower()
                if action == "create":
                    result["command_response"] = "🤝 Trade creation system coming soon! For now, use direct player interaction."
                elif action == "accept":
                    result["command_response"] = "✅ Trade acceptance system coming soon!"
                else:
                    result["command_response"] = "Usage: /trade create <player> <items> or /trade accept <trade_id>"
            else:
                result["command_response"] = "Usage: /trade <create|accept> [parameters]"
                
        elif command == "/auction":
            if len(parts) > 1:
                action = parts[1].lower()
                if action == "create":
                    result["command_response"] = "🔨 Auction creation system coming soon!"
                else:
                    result["command_response"] = "Usage: /auction create <item> <starting_price> <duration>"
            else:
                result["command_response"] = "Usage: /auction create <item> <starting_price> <duration>"
            
        elif command == "/help":
            commands = self.get_available_commands()
            help_text = "Available commands:\n" + "\n".join([f"{cmd['command']} - {cmd['description']}" for cmd in commands])
            result["command_response"] = help_text
            
        else:
            result["valid"] = False
            result["command_response"] = f"Unknown command: {command}. Type /help for available commands."
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the enhanced chat plugin."""
        return {
            "enabled": self._enabled,
            "total_emotes": len(self._emotes),
            "total_channels": len(self._chat_channels),
            "active_cooldowns": len(self._player_cooldowns)
        }
    
    def shutdown(self) -> bool:
        """Shutdown the enhanced chat plugin."""
        try:
            self._enabled = False
            self._player_cooldowns.clear()
            print("💬 Enhanced Chat Plugin shutdown")
            return True
        except Exception as e:
            print(f"💬 Error shutting down Enhanced Chat Plugin: {e}")
            return False

# Plugin entry point
def create_plugin():
    """Factory function to create the plugin instance."""
    return EnhancedChatPlugin()
