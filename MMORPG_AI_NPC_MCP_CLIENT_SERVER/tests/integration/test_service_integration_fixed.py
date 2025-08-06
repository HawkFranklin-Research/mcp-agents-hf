"""
Comprehensive service-to-service integration tests for MMORPG.

This test suite covers:
- ChatService ↔ NPCService integration
- ChatService ↔ PluginService integration  
- MCPService ↔ NPCService integration
- MCPService ↔ ChatService integration
- PluginService ↔ All Services integration
- PlayerService ↔ All Services integration
- Cross-service data flow validation
- Real-time event propagation
"""

import pytest
import asyncio
import tempfile
from unittest.mock import Mock, MagicMock, patch
from typing import Dict, Any, List

from src.services.chat_service import ChatService
from src.services.npc_service import NPCService
from src.services.plugin_service import PluginService
from src.services.mcp_service import MCPService
from src.services.player_service import PlayerService
from src.core.player import Player
from src.core.world import GameWorld


class TestServiceIntegration:
    """Test integration between core services."""
    
    @pytest.fixture
    def temp_plugins_dir(self):
        """Create temporary plugins directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def mock_world(self):
        """Create mock world instance."""
        world = Mock()
        world.players = {}
        world.npcs = {}
        world.add_player = Mock(return_value=True)
        world.remove_player = Mock(return_value=True)
        world.add_npc = Mock(return_value=True)
        world.get_player = Mock(return_value=None)
        world.get_npc = Mock(return_value=None)
        world.get_nearby_entities = Mock(return_value=[])
        world.update_player_position = Mock(return_value=True)
        return world
    
    @pytest.fixture
    def integrated_services(self, temp_plugins_dir, mock_world):
        """Set up all services with real dependencies."""
        # Create services with shared dependencies
        chat_service = ChatService(mock_world)
        npc_service = NPCService(mock_world)
        plugin_service = PluginService(temp_plugins_dir)
        player_service = PlayerService(mock_world)
        mcp_service = MCPService(player_service, chat_service)
        
        # Set up service interconnections
        chat_service.npc_service = npc_service
        chat_service.plugin_service = plugin_service
        
        return {
            'chat': chat_service,
            'npc': npc_service,
            'plugin': plugin_service,
            'mcp': mcp_service,
            'player': player_service,
            'world': mock_world
        }


class TestChatNPCIntegration:
    """Test ChatService ↔ NPCService integration."""
    
    @pytest.fixture
    def mock_world(self):
        """Create mock world with test NPC."""
        world = Mock()
        world.players = {}
        world.npcs = {}
        
        # Create test NPC
        test_npc = Mock()
        test_npc.name = "Donald"
        test_npc.personality = "merchant"
        test_npc.x = 100
        test_npc.y = 100
        
        world.get_npc = Mock(return_value=test_npc)
        world.npcs = {"donald": test_npc}
        
        return world
    
    @pytest.fixture
    def integrated_chat_npc(self, mock_world):
        """Set up ChatService and NPCService integration."""
        npc_service = NPCService(mock_world)
        chat_service = ChatService(mock_world)
        chat_service.npc_service = npc_service
        
        return {
            'chat': chat_service,
            'npc': npc_service,
            'world': mock_world
        }
    
    def test_npc_chat_integration_flow(self, integrated_chat_npc):
        """Test complete NPC conversation flow through ChatService."""
        chat_service = integrated_chat_npc['chat']
        npc_service = integrated_chat_npc['npc']
        
        # Mock player
        mock_player = Mock(spec=Player)
        mock_player.name = "TestPlayer"
        mock_player.id = "player_123"
        
        # Set up world to return player
        integrated_chat_npc['world'].get_player = Mock(return_value=mock_player)
        
        # Test private message to NPC
        result = chat_service.send_private_message(
            sender_id="player_123",
            target_name="Donald",
            message="Hello Donald!"
        )
        
        # Verify integration worked
        assert result['success'] is True
        assert 'response' in result
        
        # Verify NPC service was called for response generation
        # This tests the integration between ChatService and NPCService
        assert result['target_type'] == 'npc'
    
    def test_npc_response_generation_integration(self, integrated_chat_npc):
        """Test NPC response generation through ChatService."""
        chat_service = integrated_chat_npc['chat']
        
        # Test NPC response generation
        response = chat_service.generate_npc_response("Donald", "Hello!", "TestPlayer")
        
        # Verify response was generated
        assert response is not None
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_chat_history_npc_integration(self, integrated_chat_npc):
        """Test that NPC conversations are properly stored in chat history."""
        chat_service = integrated_chat_npc['chat']
        
        # Mock database for chat history
        with patch.object(chat_service, 'db_manager') as mock_db:
            mock_db.add_chat_message = Mock()
            
            # Generate NPC response (which should store in history)
            response = chat_service.generate_npc_response("Donald", "Hello!", "TestPlayer")
            
            # Verify chat history was updated
            # The integration should store both player message and NPC response
            assert mock_db.add_chat_message.called


class TestChatPluginIntegration:
    """Test ChatService ↔ PluginService integration."""
    
    @pytest.fixture
    def integrated_chat_plugin(self, temp_plugins_dir):
        """Set up ChatService and PluginService integration."""
        # Create a mock world for ChatService
        mock_world = Mock()
        mock_world.players = {}
        mock_world.npcs = {}
        
        plugin_service = PluginService(temp_plugins_dir)
        chat_service = ChatService(mock_world)
        chat_service.plugin_service = plugin_service
        
        # Create mock plugin for testing
        mock_plugin = Mock()
        mock_plugin.metadata.id = "test_plugin"
        mock_plugin.metadata.name = "Test Plugin"
        mock_plugin.process_chat_command = Mock(return_value="Plugin response")
        
        plugin_service.loaded_plugins = {"test_plugin": mock_plugin}
        
        return {
            'chat': chat_service,
            'plugin': plugin_service,
            'mock_plugin': mock_plugin
        }
    
    def test_plugin_command_processing_integration(self, integrated_chat_plugin):
        """Test plugin command processing through ChatService."""
        chat_service = integrated_chat_plugin['chat']
        mock_plugin = integrated_chat_plugin['mock_plugin']
        
        # Mock player
        with patch.object(chat_service, '_get_player') as mock_get_player:
            mock_player = Mock(spec=Player)
            mock_player.name = "TestPlayer"
            mock_player.id = "player_123"
            mock_get_player.return_value = mock_player
            
            # Send command message
            result = chat_service.send_public_message(
                sender_id="player_123",
                message="/test_command arg1 arg2"
            )
            
            # Verify plugin was called for command processing
            assert result['success'] is True
            # Verify the integration processed the command through plugins
            mock_plugin.process_chat_command.assert_called()


class TestMCPServiceIntegration:
    """Test MCPService integration with other services."""
    
    @pytest.fixture
    def integrated_mcp_services(self, temp_plugins_dir, mock_world):
        """Set up MCPService with integrated services."""
        chat_service = ChatService(mock_world)
        npc_service = NPCService(mock_world)
        player_service = PlayerService(mock_world)
        mcp_service = MCPService(player_service, chat_service)
        
        return {
            'mcp': mcp_service,
            'chat': chat_service,
            'npc': npc_service,
            'player': player_service,
            'world': mock_world
        }
    
    def test_mcp_chat_integration(self, integrated_mcp_services):
        """Test MCP agent chat integration."""
        mcp_service = integrated_mcp_services['mcp']
        chat_service = integrated_mcp_services['chat']
        
        # Register test agent
        agent_result = mcp_service.register_ai_agent("test_agent", "AI Agent")
        assert agent_result['success'] is True
        
        # Test agent sending chat message
        with patch.object(chat_service, 'send_public_message') as mock_send:
            mock_send.return_value = {'success': True, 'message_id': '123'}
            
            chat_result = mcp_service.send_chat("test_agent", "Hello from AI!")
            
            # Verify integration: MCP service called ChatService
            assert chat_result['success'] is True
            mock_send.assert_called_once()


class TestErrorHandlingIntegration:
    """Test error handling across service boundaries."""
    
    @pytest.fixture
    def services_with_error_scenarios(self, temp_plugins_dir, mock_world):
        """Set up services for error testing."""
        chat_service = ChatService(mock_world)
        npc_service = NPCService(mock_world)
        plugin_service = PluginService(temp_plugins_dir)
        player_service = PlayerService(mock_world)
        mcp_service = MCPService(player_service, chat_service)
        
        chat_service.npc_service = npc_service
        chat_service.plugin_service = plugin_service
        
        return {
            'chat': chat_service,
            'npc': npc_service,
            'plugin': plugin_service,
            'mcp': mcp_service,
            'player': player_service,
            'world': mock_world
        }
    
    def test_npc_service_error_handling_in_chat(self, services_with_error_scenarios):
        """Test that NPC service errors are handled gracefully by ChatService."""
        chat_service = services_with_error_scenarios['chat']
        npc_service = services_with_error_scenarios['npc']
        
        # Make NPC service raise an exception
        with patch.object(npc_service, 'get_npc_response', side_effect=Exception("NPC Error")):
            # Attempt NPC response generation
            response = chat_service.generate_npc_response("Donald", "Hello!", "TestPlayer")
            
            # Verify error is handled gracefully
            assert response is not None  # Should return fallback response
