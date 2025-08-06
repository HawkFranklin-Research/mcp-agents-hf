"""
Game Engine - Singleton pattern for centralized game management.
"""

import threading
from typing import Dict, Any, Optional
from ..interfaces.game_interfaces import IGameEngine, IGameWorld
from ..core.world import GameWorld
from ..services.player_service import PlayerService
from ..services.chat_service import ChatService
from ..services.npc_service import NPCService
from ..services.mcp_service import MCPService
from ..services.plugin_service import PluginService


class GameEngine(IGameEngine):
    """Singleton Game Engine managing all game services and state."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(GameEngine, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self._running = False
        self._services: Dict[str, Any] = {}
        
        # Initialize core components
        self._game_world = GameWorld()
        
        # Initialize services
        self._player_service = PlayerService(self._game_world)
        self._plugin_service = PluginService("plugins")
        self._chat_service = ChatService(self._game_world, self._plugin_service)
        self._npc_service = NPCService(self._game_world)
        self._mcp_service = MCPService(self._player_service, self._chat_service)
        
        # Register services
        self._services.update({
            'player': self._player_service,
            'chat': self._chat_service,
            'npc': self._npc_service,
            'mcp': self._mcp_service,
            'plugin': self._plugin_service
        })
        
        print("[GameEngine] Initialized with all services")
    
    def start(self) -> bool:
        """Start the game engine."""
        try:
            if self._running:
                print("[GameEngine] Already running")
                return True
            
            # Set up plugin context
            self._plugin_service.set_game_context({
                'game_world': self._game_world,
                'player_service': self._player_service,
                'chat_service': self._chat_service,
                'npc_service': self._npc_service,
                'mcp_service': self._mcp_service
            })
            
            # Load plugins
            plugin_count = self._plugin_service.load_plugins()
            print(f"[GameEngine] Loaded {plugin_count} plugins")
            
            # Initialize default world state
            self._initialize_world()
            
            self._running = True
            print("[GameEngine] Started successfully")
            return True
        
        except Exception as e:
            print(f"[GameEngine] Error starting: {e}")
            return False
    
    def stop(self) -> bool:
        """Stop the game engine."""
        try:
            if not self._running:
                return True
            
            # Unload all plugins
            for plugin_id in list(self._plugin_service.get_loaded_plugins()):
                self._plugin_service.unload_plugin(plugin_id)
            
            self._running = False
            print("[GameEngine] Stopped successfully")
            return True
        
        except Exception as e:
            print(f"[GameEngine] Error stopping: {e}")
            return False
    
    def get_world(self) -> IGameWorld:
        """Get the game world instance."""
        return self._game_world
    
    def register_service(self, service_name: str, service: Any) -> bool:
        """Register a service with the engine."""
        try:
            self._services[service_name] = service
            print(f"[GameEngine] Registered service: {service_name}")
            return True
        except Exception as e:
            print(f"[GameEngine] Error registering service {service_name}: {e}")
            return False
    
    def get_service(self, service_name: str) -> Optional[Any]:
        """Get a registered service."""
        return self._services.get(service_name)
    
    # Convenience methods for common operations
    def get_player_service(self) -> PlayerService:
        """Get player service."""
        return self._player_service
    
    def get_chat_service(self) -> ChatService:
        """Get chat service."""
        return self._chat_service
    
    def get_npc_service(self) -> NPCService:
        """Get NPC service."""
        return self._npc_service
    
    def get_mcp_service(self) -> MCPService:
        """Get MCP service."""
        return self._mcp_service
    
    def get_plugin_service(self) -> PluginService:
        """Get plugin service."""
        return self._plugin_service
    
    def is_running(self) -> bool:
        """Check if engine is running."""
        return self._running

    def _initialize_world(self):
        """Initialize the world with default NPCs and setup."""
        try:
            # Add Donald NPC with new behavior
            donald_npc = {
                'id': 'donald',
                'name': 'Donald the Trader',
                'x': 400, 'y': 200,
                'char': '💼',
                'type': 'trader',
                'personality': 'donald'
            }
            self._npc_service.register_npc('donald', donald_npc)
            
            # Register addon NPCs
            self._register_addon_npcs()
            
            # Initialize default sample plugin if in dev mode
            self._plugin_service.create_sample_plugin()
            
            print("[GameEngine] World initialized with default content")
        
        except Exception as e:
            print(f"[GameEngine] Error initializing world: {e}")

    def _register_addon_npcs(self):
        """Register NPC addons that can handle private message commands."""
        try:
            # Import the Read2Burn service
            from ..addons.read2burn_addon import read2burn_service
            
            # Register the Read2Burn NPC first
            read2burn_npc = {
                'id': 'read2burn',
                'name': '📮 Read2Burn Service',
                'x': 100, 'y': 375,
                'char': '📮',
                'type': 'service',
                'personality': 'read2burn',
                'description': 'Secure message service - send private messages that auto-delete after reading'
            }
            self._npc_service.register_npc('read2burn', read2burn_npc)
            
            # Register the addon for handling private message commands
            # The Read2BurnService already implements handle_command(player_id, command)
            if not hasattr(self._game_world, 'addon_npcs'):
                self._game_world.addon_npcs = {}
            self._game_world.addon_npcs['read2burn'] = read2burn_service
            
            print("[GameEngine] Read2Burn addon registered successfully")
            
        except ImportError as e:
            print(f"[GameEngine] Could not import Read2Burn service: {e}")
        except Exception as e:
            print(f"[GameEngine] Error registering Read2Burn addon: {e}")
        
        # Auto-register self-contained addons
        self._auto_register_addons()
    
    def _auto_register_addons(self):
        """Automatically register all self-contained addons."""
        auto_register_addons = [
            ('weather_oracle_addon', 'auto_register'),
            ('duckduckgo_search_oracle_addon', 'auto_register'),
            ('huggingface_hub_addon', 'auto_register'),
        ]
        
        for addon_module, auto_register_func in auto_register_addons:
            try:
                # Use importlib for cleaner imports
                import importlib
                full_module_name = f'src.addons.{addon_module}'
                module = importlib.import_module(full_module_name)
                auto_register = getattr(module, auto_register_func)
                
                # Call the auto-register function with the game engine
                success = auto_register(self)
                if success:
                    print(f"[GameEngine] Auto-registered {addon_module} successfully")
                else:
                    print(f"[GameEngine] Failed to auto-register {addon_module}")
                    
            except ImportError as e:
                print(f"[GameEngine] Could not import {addon_module}: {e}")
            except Exception as e:
                print(f"[GameEngine] Error auto-registering {addon_module}: {e}")
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get comprehensive engine status."""
        try:
            all_players = self._player_service.get_all_players()
            all_npcs = self._npc_service.get_all_npcs()
            loaded_plugins = self._plugin_service.get_loaded_plugins()
            recent_chat = self._chat_service.get_recent_messages(5)
            
            return {
                'running': self._running,
                'services': list(self._services.keys()),
                'statistics': {
                    'total_players': len(all_players),
                    'active_players': len([p for p in all_players.values() if p.is_active()]),
                    'total_npcs': len(all_npcs),
                    'loaded_plugins': len(loaded_plugins),
                    'recent_messages': len(recent_chat)
                },
                'loaded_plugins': loaded_plugins,
                'world_state': self._game_world.get_world_state() if hasattr(self._game_world, 'get_world_state') else {}
            }
        
        except Exception as e:
            return {'error': str(e), 'running': self._running}


# Convenience function to get the singleton instance
def get_game_engine() -> GameEngine:
    """Get the singleton game engine instance."""
    return GameEngine()
