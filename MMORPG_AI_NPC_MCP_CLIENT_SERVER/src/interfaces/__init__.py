"""
Interface definitions for clean architecture.
"""

from .game_interfaces import IGameEngine, IGameWorld
from .service_interfaces import (
    IPlayerService, IChatService, INPCService, 
    IMCPService, IPluginService
)
from .npc_interfaces import INPCAddon, INPCBehavior
from .plugin_interfaces import IPlugin, PluginMetadata

__all__ = [
    # Core interfaces
    'IGameEngine',
    'IGameWorld',
    
    # Service interfaces
    'IPlayerService',
    'IChatService', 
    'INPCService',
    'IMCPService',
    'IPluginService',
    
    # NPC interfaces
    'INPCAddon',
    'INPCBehavior',
    
    # Plugin interfaces
    'IPlugin',
    'PluginMetadata'
]
