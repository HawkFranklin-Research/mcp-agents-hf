#!/usr/bin/env python3
"""
Simple test for world events auto-refresh fix
"""

import pytest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.core.game_engine import GameEngine
from src.facades.game_facade import GameFacade


def test_world_events_method_exists():
    """Test that the get_world_events method exists and works."""
    try:
        game_engine = GameEngine()
        game_facade = GameFacade(game_engine)
        
        # Test that the method exists
        assert hasattr(game_facade, 'get_world_events'), "GameFacade missing get_world_events method"
        
        # Test that the method is callable
        method = getattr(game_facade, 'get_world_events')
        assert callable(method), "get_world_events is not callable"
        
        # Test calling the method
        world_events = game_facade.get_world_events()
        assert isinstance(world_events, list), "get_world_events should return a list"
        
    except Exception as e:
        pytest.fail(f"World events test failed: {e}")


def test_auto_refresh_fix():
    """Test that the auto-refresh returns correct number of outputs."""
    try:
        from src.ui.interface_manager import InterfaceManager
        
        game_engine = GameEngine()
        game_facade = GameFacade(game_engine)
        interface_manager = InterfaceManager(game_facade)
        
        # Test that the auto-refresh method exists
        assert hasattr(interface_manager, '_auto_refresh_game_state'), "Missing _auto_refresh_game_state method"
        
        # Test calling with basic state
        result = interface_manager._auto_refresh_game_state()
        
        # Should return 8 values (including world_events)
        assert len(result) == 8, f"_auto_refresh_game_state should return 8 values, got {len(result)}"
        
    except Exception as e:
        pytest.fail(f"Auto-refresh test failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__])