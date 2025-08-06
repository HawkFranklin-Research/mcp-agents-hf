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
    _lock = threading.RLock()  # Use RLock instead of Lock to prevent deadlocks
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(GameEngine, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        with self._lock:  # Ensure thread safety during initialization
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
            
            # Load addons
            self._load_addons()
            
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

    def _load_addons(self):
        """Load and instantiate addon classes for auto-registration."""
        try:
            print("[GameEngine] Loading addons...")
            
            # Import and instantiate SearchHF addon (auto-registers via NPCAddon.__init__)
            from ..addons.searchhf_addon import SearchHFOracleAddon
            searchhf_addon = SearchHFOracleAddon()
            print(f"[GameEngine] Successfully loaded SearchHF addon: {searchhf_addon.addon_name}")
            
            # Import more addons here as needed...
            
            print("[GameEngine] Addon loading completed")
            
        except Exception as e:
            print(f"[GameEngine] Error loading addons: {e}")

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
        # Auto-register self-contained addons
        self._auto_register_addons()
    def _auto_register_addons(self):
        """Automatically discover and register all self-contained addons."""
        import os
        import importlib
        
        # Get the addons directory path
        addons_dir = os.path.join(os.path.dirname(__file__), '..', 'addons')
        addons_dir = os.path.abspath(addons_dir)
        
        if not os.path.exists(addons_dir):
            print(f"[GameEngine] Addons directory not found: {addons_dir}")
            return
        
        print(f"[GameEngine] Scanning for addons in: {addons_dir}")
        
        # Scan all Python files in addons directory
        for filename in os.listdir(addons_dir):
            if not filename.endswith('.py') or filename.startswith('__'):
                continue
                
            addon_module_name = filename[:-3]  # Remove .py extension
            
            try:
                # Import the module
                full_module_name = f'src.addons.{addon_module_name}'
                module = importlib.import_module(full_module_name)
                
                # Check if module has an auto_register function
                if hasattr(module, 'auto_register'):
                    auto_register_func = getattr(module, 'auto_register')
                    
                    # Verify it's a callable function
                    if callable(auto_register_func):
                        print(f"[GameEngine] Found auto_register function in {addon_module_name}")
                        
                        # Call the auto-register function with the game engine
                        success = auto_register_func(self)
                        if success:
                            print(f"[GameEngine] Auto-registered {addon_module_name} successfully")
                        else:
                            print(f"[GameEngine] Failed to auto-register {addon_module_name}")
                    else:
                        print(f"[GameEngine] auto_register in {addon_module_name} is not callable")
                else:
                    print(f"[GameEngine] No auto_register function found in {addon_module_name} (skipping)")
                    
            except ImportError as e:
                print(f"[GameEngine] Could not import addon {addon_module_name}: {e}")
            except Exception as e:
                print(f"[GameEngine] Error auto-registering {addon_module_name}: {e}")
    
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
