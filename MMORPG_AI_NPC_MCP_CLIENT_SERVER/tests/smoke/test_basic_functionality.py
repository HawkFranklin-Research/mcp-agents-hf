#!/usr/bin/env python3
"""
Smoke Tests for Basic Functionality

Quick sanity checks to ensure core systems are working.
"""

import pytest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.core.game_engine import GameEngine
from src.facades.game_facade import GameFacade


@pytest.mark.smoke
class TestBasicFunctionality:
    """Smoke tests for critical functionality."""
    
    def test_game_engine_starts(self):
        """Test that game engine can start successfully."""
        engine = GameEngine()
        assert engine is not None
        
        # Should be able to start without errors
        engine.start()
        assert engine._running
        
        # Should be able to stop
        engine.stop()
        assert not engine._running
    
    def test_services_initialize(self):
        """Test that all services initialize correctly."""
        engine = GameEngine()
        
        # All services should be accessible
        services = ['player', 'chat', 'npc', 'mcp', 'plugin']
        for service_name in services:
            service = engine.get_service(service_name)
            assert service is not None, f"{service_name} service should initialize"
    
    def test_facade_basic_operations(self):
        """Test that facade basic operations work."""
        facade = GameFacade()
        
        # Should be able to join game        player_id = facade.join_game("SmokeTestPlayer")
        assert player_id is not None
        
        try:
            # Should be able to get player stats
            stats = facade.get_player_stats(player_id)
            assert stats is not None
            assert 'active' in stats  # Changed from 'x' to 'active' as per current structure
            assert 'hp' in stats
            
            # Should be able to move player
            success, position, events = facade.move_player(player_id, "right")
            assert success
            assert position is not None
            
            # Should be able to send message
            msg_result = facade.send_public_message(player_id, "Smoke test message")
            assert msg_result is not None
            
            # Should be able to get game state
            game_state = facade.get_game_state()
            assert isinstance(game_state, dict)
            assert 'players' in game_state
            
        finally:
            facade.leave_game(player_id)
    
    def test_npcs_exist(self):
        """Test that NPCs are loaded."""
        facade = GameFacade()
        
        game_state = facade.get_game_state()
        npcs = game_state.get('npcs', {})
        
        # Should have at least one NPC
        assert len(npcs) > 0, "Should have NPCs loaded"
        
        # Donald should exist
        donald_exists = any(
            npc.get('id') == 'donald' or npc.get('name') == 'Donald the Trader' 
            for npc in npcs.values()
        )
        assert donald_exists, "Donald NPC should exist"
    
    def test_plugins_directory_exists(self):
        """Test that plugins directory and files exist."""
        plugins_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'plugins'
        )
        
        assert os.path.exists(plugins_dir), "Plugins directory should exist"
        
        # Check for at least one plugin file
        plugin_files = [f for f in os.listdir(plugins_dir) if f.endswith('.py')]
        assert len(plugin_files) > 0, "Should have at least one plugin file"
    
    def test_documentation_exists(self):
        """Test that essential documentation exists."""
        doc_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'Documentation'
        )
        
        assert os.path.exists(doc_dir), "Documentation directory should exist"
        
        essential_docs = [
            'DEVELOPER_DOCUMENTATION.md',
            'NPC_Addon_Development_Guide.md',
            'ROADMAP.md'
        ]
        
        for doc_file in essential_docs:
            doc_path = os.path.join(doc_dir, doc_file)
            assert os.path.exists(doc_path), f"Documentation {doc_file} should exist"
    
    def test_project_structure(self):
        """Test that project structure is correct."""
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        
        essential_dirs = [
            'src/core',
            'src/services',
            'src/facades',
            'src/ui',
            'plugins',
            'tests',
            'Documentation'
        ]
        
        for dir_path in essential_dirs:
            full_path = os.path.join(base_path, dir_path)
            assert os.path.exists(full_path), f"Directory {dir_path} should exist"
        
        essential_files = [
            'app.py',
            'src/core/game_engine.py',
            'src/facades/game_facade.py',
            'src/ui/interface_manager.py'
        ]
        
        for file_path in essential_files:
            full_path = os.path.join(base_path, file_path)
            assert os.path.exists(full_path), f"File {file_path} should exist"
    
    def test_keyboard_script_generation(self):
        """Test that keyboard script can be generated."""
        from src.ui.huggingface_ui import HuggingFaceUI
        
        facade = GameFacade()
        ui = HuggingFaceUI(facade)
        
        script = ui.get_keyboard_script()
        assert isinstance(script, str)
        assert len(script) > 0
        assert 'keydown' in script.lower()
    
    def test_private_chat_proximity(self):
        """Test that proximity detection works for private chat."""
        facade = GameFacade()
        
        player_id = facade.join_game("ProximityTestPlayer")
        
        try:
            # Should be able to get proximity info
            proximity = facade.get_proximity_info(player_id)
            assert isinstance(proximity, dict)
            assert 'nearby_entities' in proximity
            
        finally:
            facade.leave_game(player_id)
