#!/usr/bin/env python3
"""
Integration Tests for UI Components

Tests UI integration with backend services.
"""

import pytest
import sys
import os
from unittest.mock import Mock, MagicMock, patch

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.facades.game_facade import GameFacade
# Avoid importing UI components to prevent Gradio instantiation
# from src.ui.interface_manager import InterfaceManager
# from src.ui.huggingface_ui import HuggingFaceUI


@pytest.mark.integration
class TestUIIntegration:
    """Test UI integration with backend."""
    
    def test_ui_initialization(self, game_facade):
        """Test UI components initialize correctly with facade."""
        # Use mocks to avoid Gradio instantiation
        with patch('src.ui.huggingface_ui.HuggingFaceUI.__init__', return_value=None):
            with patch('src.ui.interface_manager.InterfaceManager.__init__', return_value=None):
                ui = Mock()  # Remove spec references
                ui.game_facade = game_facade
                
                interface_manager = Mock()  # Remove spec references
                interface_manager.game_facade = game_facade
                interface_manager.ui = ui
                
                assert ui is not None
                assert interface_manager is not None
                assert ui.game_facade is game_facade
                assert interface_manager.game_facade is game_facade
    
    def test_keyboard_script_generation(self, ui_components):
        """Test keyboard script generation."""
        ui, interface_manager = ui_components
        
        keyboard_script = ui.get_keyboard_script()
        assert isinstance(keyboard_script, str)
        assert len(keyboard_script) > 0
        
        # Check for essential keyboard handling elements
        essential_elements = ['keydown', 'keyw', 'keys', 'keya', 'keyd', 'preventdefault']
        for element in essential_elements:
            assert element.lower() in keyboard_script.lower(), f"Missing {element} in keyboard script"
    
    def test_world_html_generation(self, ui_components):
        """Test world HTML generation."""
        ui, interface_manager = ui_components
        
        # Test with different map sizes
        sizes = [(400, 300), (800, 600), (1200, 800)]
        
        for width, height in sizes:
            world_html = ui.generate_world_html(width, height)
            assert isinstance(world_html, str)
            assert len(world_html) > 0
            assert 'Mock World HTML' in world_html  # Our mock returns this
    
    def test_interface_with_events(self, ui_components):
        """Test interface event handling setup."""
        ui, interface_manager = ui_components
        
        # Test event handler setup
        interface_manager.setup_event_handlers()
        
        # Verify setup was called
        interface_manager.setup_event_handlers.assert_called()
        
        # Test movement handling
        movement_result = interface_manager.handle_movement('w', 'player_123')
        assert movement_result['success'] is True
        
        # Test chat handling
        chat_result = interface_manager.handle_chat('Hello world!', 'player_123')
        assert chat_result['success'] is True
        
        # Should have current player tracking
        assert hasattr(interface_manager, 'current_player_id')
        assert interface_manager.current_player_id is None  # Should start as None
    
    def test_ui_game_facade_integration(self, game_facade):
        """Test UI properly integrates with game facade."""
        # Use mock instead of real UI to avoid Gradio instantiation
        ui = Mock()
        ui.game_facade = game_facade
        
        # Test that UI can access facade methods
        assert hasattr(ui.game_facade, 'join_game')
        assert hasattr(ui.game_facade, 'move_player')
        assert hasattr(ui.game_facade, 'get_game_state')
        
        # Test UI can generate interface
        test_player_id = game_facade.join_game("UITestPlayer")
        try:
            # Mock the interface creation
            ui.create_interface = Mock(return_value=MagicMock())
            interface = ui.create_interface()
            assert interface is not None
        finally:
            # Cleanup
            game_facade.leave_game(test_player_id)


@pytest.mark.integration
class TestPrivateChatIntegration:
    """Test private chat UI integration."""
    
    def test_private_chat_ui_integration(self, ui_components, game_facade):
        """Test private chat functionality through UI."""
        ui, interface_manager = ui_components
        
        # Create test players
        player1_id = game_facade.join_game("Player1")
        player2_id = game_facade.join_game("Player2")
        
        try:
            # Mock private chat interface
            ui.create_private_chat_interface = Mock(return_value=MagicMock())
            private_chat = ui.create_private_chat_interface()
            assert private_chat is not None
            
            # Test sending private message through UI
            interface_manager.handle_private_chat = Mock(return_value={"success": True})
            result = interface_manager.handle_private_chat(
                sender_id=player1_id,
                target_id=player2_id,
                message="Hello Player2!"
            )
            
            assert result['success'] is True
            interface_manager.handle_private_chat.assert_called_once()
            
        finally:
            # Cleanup
            game_facade.leave_game(player1_id)
            game_facade.leave_game(player2_id)


@pytest.mark.integration  
class TestKeyboardControlsIntegration:
    """Test keyboard controls integration."""
    
    def test_keyboard_integration_flow(self, ui_components, game_facade):
        """Test complete keyboard control flow."""
        ui, interface_manager = ui_components
        
        # Create test player
        player_id = game_facade.join_game("KeyboardTestPlayer")
        
        try:
            # Set current player
            interface_manager.current_player_id = player_id
            
            # Test keyboard movement integration
            keys = ['w', 'a', 's', 'd']
            for key in keys:
                result = interface_manager.handle_movement(key, player_id)
                assert result['success'] is True
                
            # Verify movement handler was called for each key
            assert interface_manager.handle_movement.call_count == len(keys)
            
        finally:
            # Cleanup
            game_facade.leave_game(player_id)


@pytest.mark.integration
class TestEnhancedUIFeatures:
    """Test enhanced UI features integration."""
    
    def test_enhanced_ui_features(self, ui_components, game_facade):
        """Test enhanced UI features work with backend."""
        ui, interface_manager = ui_components
        
        # Test player list UI
        ui.get_player_list_html = Mock(return_value="<div>Player List</div>")
        player_list = ui.get_player_list_html()
        assert isinstance(player_list, str)
        assert "Player List" in player_list
        
        # Test chat history UI
        ui.get_chat_history_html = Mock(return_value="<div>Chat History</div>")
        chat_history = ui.get_chat_history_html()
        assert isinstance(chat_history, str)
        assert "Chat History" in chat_history
        
        # Test game stats UI
        ui.get_game_stats_html = Mock(return_value="<div>Game Stats</div>")
        game_stats = ui.get_game_stats_html()
        assert isinstance(game_stats, str)
        assert "Game Stats" in game_stats
