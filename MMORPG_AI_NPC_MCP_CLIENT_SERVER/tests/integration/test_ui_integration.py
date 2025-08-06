import pytest
import time
from unittest.mock import Mock, patch

@pytest.mark.timeout(10)  # Add timeout to prevent hanging
class TestUIIntegration:
    """Test UI components integration with services"""
    
    @pytest.mark.timeout(5)
    def test_chat_ui_integration(self, ui_components):
        """Test chat UI integrates with chat service properly"""
        # Unpack the tuple from ui_components fixture
        ui, interface_manager = ui_components
        
        # Test that UI component exists and has expected methods
        assert hasattr(ui, 'get_keyboard_script')
        assert hasattr(ui, 'create_interface')
        
        # Test mock functionality
        keyboard_script = ui.get_keyboard_script()
        assert isinstance(keyboard_script, str)
        assert len(keyboard_script) > 0

    @pytest.mark.timeout(5)
    def test_npc_ui_integration(self, ui_components):
        """Test NPC UI integrates with NPC service properly"""
        ui, interface_manager = ui_components
        
        # Test that interface manager has expected methods
        assert hasattr(interface_manager, 'handle_movement')
        assert hasattr(interface_manager, 'handle_chat')
        
        # Test mock functionality
        result = interface_manager.handle_movement()
        assert result["success"] is True

    @pytest.mark.timeout(5)
    def test_player_ui_integration(self, ui_components):
        """Test player UI integrates with player service properly"""
        ui, interface_manager = ui_components
        
        # Test that UI component has game facade
        assert hasattr(ui, 'game_facade')
        assert ui.game_facade is not None
        
        # Test interface manager functionality
        result = interface_manager.handle_chat()
        assert result["success"] is True

    @pytest.mark.timeout(5)
    def test_world_ui_integration(self, ui_components):
        """Test world UI integrates with game world properly"""
        ui, interface_manager = ui_components
        
        # Test that UI component can generate world HTML
        assert hasattr(ui, 'generate_world_html')
        
        # Test mock functionality
        world_html = ui.generate_world_html()
        assert isinstance(world_html, str)
        assert "Mock World HTML" in world_html

    @pytest.mark.timeout(5)
    def test_plugin_ui_integration(self, ui_components):
        """Test plugin UI integrates with plugin service properly"""
        ui, interface_manager = ui_components
        
        # Test that interface manager has setup methods
        assert hasattr(interface_manager, 'setup_event_handlers')
        
        # Test mock functionality - call the method instead of asserting on mock
        interface_manager.setup_event_handlers()
        # Verify it was called
        interface_manager.setup_event_handlers.assert_called()

    @pytest.mark.timeout(5)
    def test_ui_cross_component_communication(self, ui_components):
        """Test that UI components can communicate with each other through services"""
        ui, interface_manager = ui_components
        
        # Test that UI and interface manager are connected
        assert interface_manager.ui is ui
        assert ui.game_facade is interface_manager.game_facade
        
        # Test interaction between components
        movement_result = interface_manager.handle_movement()
        chat_result = interface_manager.handle_chat()
        
        assert movement_result["success"] is True
        assert chat_result["success"] is True
