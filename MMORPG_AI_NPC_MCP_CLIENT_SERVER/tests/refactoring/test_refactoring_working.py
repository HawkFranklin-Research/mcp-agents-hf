#!/usr/bin/env python3
"""Simple test for world events auto-refresh fix"""

import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from src.core.game_engine import GameEngine
from src.facades.game_facade import GameFacade

def test_world_events_method_exists():
    """Test that the get_world_events method exists and works."""
    game_engine = GameEngine()
    game_facade = GameFacade(game_engine)
    
    assert hasattr(game_facade, "get_world_events"), "GameFacade missing get_world_events method"
    world_events = game_facade.get_world_events()
    assert isinstance(world_events, list), "get_world_events should return a list"

if __name__ == "__main__":
    pytest.main([__file__])
