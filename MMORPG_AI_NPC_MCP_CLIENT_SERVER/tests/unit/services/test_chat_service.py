"""
Comprehensive unit tests for ChatService.
Tests chat message handling, private messaging, NPC interactions, and command processing.
"""

import pytest
import time
from unittest.mock import Mock, MagicMock, patch, call
from typing import Dict, List, Tuple

# Import the service under test
from src.services.chat_service import ChatService
from src.interfaces.service_interfaces import IChatService
from src.interfaces.game_interfaces import IGameWorld


class TestChatService:
    """Test suite for ChatService functionality."""

    @pytest.fixture
    def mock_game_world(self):
        """Create a mock game world for testing."""
        mock_world = Mock(spec=IGameWorld)
        mock_world.chat_messages = []
        mock_world.chat_history_limit = 100
        
        # Mock player data
        mock_player = Mock()
        mock_player.name = "TestPlayer"
        mock_player.id = "player1"
        
        mock_world.get_player.return_value = mock_player
        mock_world.add_chat_message = Mock()
        mock_world.get_chat_history = Mock(return_value=[])
        
        # Mock NPC data
        mock_world.npcs = {
            "npc1": {"name": "TestNPC", "personality": "wise_teacher"},
            "merchant": {"name": "ShopKeeper", "personality": "merchant"}
        }
        mock_world.get_all_npcs = Mock(return_value=mock_world.npcs)
        
        return mock_world
    
    @pytest.fixture
    def mock_plugin_service(self):
        """Create a mock plugin service for testing."""
        mock_service = Mock()
        mock_service.loaded_plugins = {}
        return mock_service
    
    @pytest.fixture
    def mock_enhanced_chat_plugin(self):
        """Create a mock enhanced chat plugin."""
        mock_plugin = Mock()
        mock_plugin.is_enabled.return_value = True
        mock_plugin.process_message.return_value = {
            'is_command': False,
            'processed': None,
            'valid': True
        }
        return mock_plugin
    
    @pytest.fixture
    def chat_service(self, mock_game_world, mock_plugin_service):
        """Create a ChatService instance for testing."""
        return ChatService(mock_game_world, mock_plugin_service)
    
    @pytest.fixture
    def chat_service_no_plugins(self, mock_game_world):
        """Create a ChatService instance without plugins for testing."""
        return ChatService(mock_game_world, None)
    
    # Basic Functionality Tests
    @pytest.mark.unit
    def test_chat_service_initialization(self, mock_game_world, mock_plugin_service):
        """Test that ChatService initializes correctly."""
        service = ChatService(mock_game_world, mock_plugin_service)
        assert service.game_world == mock_game_world
        assert service.plugin_service == mock_plugin_service
        assert isinstance(service, IChatService)
    
    @pytest.mark.unit
    def test_chat_service_initialization_without_plugins(self, mock_game_world):
        """Test ChatService initialization without plugin service."""
        service = ChatService(mock_game_world, None)
        assert service.game_world == mock_game_world
        assert service.plugin_service is None
    
    # Public Message Tests
    @pytest.mark.unit
    def test_send_public_message_basic(self, chat_service_no_plugins, mock_game_world):
        """Test sending a basic public message without plugins."""
        result = chat_service_no_plugins.send_public_message("player1", "Hello world!")
        
        assert result is True
        mock_game_world.get_player.assert_called_once_with("player1")
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="TestPlayer",
            message="Hello world!",
            message_type="public",
            sender_id="player1"
        )
    
    @pytest.mark.unit
    def test_send_public_message_with_plugins(self, chat_service, mock_game_world, mock_plugin_service, mock_enhanced_chat_plugin):
        """Test sending public message with plugin processing."""
        # Setup plugin
        mock_plugin_service.loaded_plugins = {"enhanced_chat": mock_enhanced_chat_plugin}
        mock_enhanced_chat_plugin.process_message.return_value = {
            'is_command': False,
            'processed': "Hello world! 😊",
            'valid': True
        }
        
        result = chat_service.send_public_message("player1", "Hello world!")
        
        assert result is True
        mock_enhanced_chat_plugin.process_message.assert_called_once_with("player1", "Hello world!")
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="TestPlayer",
            message="Hello world! 😊",
            message_type="public",
            sender_id="player1"
        )
    
    @pytest.mark.unit
    def test_send_public_message_command_processing(self, chat_service, mock_game_world, mock_plugin_service, mock_enhanced_chat_plugin):
        """Test public message that gets processed as a command."""
        # Setup plugin to process as command
        mock_plugin_service.loaded_plugins = {"enhanced_chat": mock_enhanced_chat_plugin}
        mock_enhanced_chat_plugin.process_message.return_value = {
            'is_command': True,
            'command_response': "Current time: 10:30 AM",
            'valid': True
        }
        
        result = chat_service.send_public_message("player1", "/time")
        
        assert result is True
        mock_enhanced_chat_plugin.process_message.assert_called_once_with("player1", "/time")
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="System",
            message="Current time: 10:30 AM",
            message_type="system",
            sender_id="system"
        )
    
    @pytest.mark.unit
    def test_send_public_message_player_not_found(self, chat_service_no_plugins, mock_game_world):
        """Test sending public message when player is not found."""
        mock_game_world.get_player.return_value = None
        
        result = chat_service_no_plugins.send_public_message("nonexistent", "Hello!")
        
        assert result is True  # Service continues with "Unknown" sender
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="Unknown",
            message="Hello!",
            message_type="public",
            sender_id="nonexistent"
        )
    
    @pytest.mark.unit
    def test_send_public_message_exception_handling(self, chat_service_no_plugins, mock_game_world):
        """Test exception handling in send_public_message."""
        mock_game_world.get_player.side_effect = Exception("Database error")
        
        result = chat_service_no_plugins.send_public_message("player1", "Hello!")
        
        assert result is False
    
    # Private Message Tests    @pytest.mark.unit
    def test_send_private_message_to_player(self, chat_service, mock_game_world):
        """Test sending private message to another player."""
        # Setup sender player
        sender_player = Mock()
        sender_player.name = "TestPlayer"
        
        # Setup target player
        target_player = Mock()
        target_player.name = "TargetPlayer"
        
        mock_game_world.get_player.side_effect = lambda pid: {
            "player1": sender_player,
            "player2": target_player
        }.get(pid)
        
        success, message = chat_service.send_private_message("player1", "player2", "Secret message")
        
        assert success is True
        assert "Message sent to TargetPlayer" in message
        
        # Check that the message was added correctly
        calls = mock_game_world.add_chat_message.call_args_list
        assert len(calls) == 1
        call_args = calls[0]
        assert "🔒 TestPlayer" in call_args.kwargs["sender"]
        assert "Secret message" in call_args.kwargs["message"]
        assert call_args.kwargs["message_type"] == "private_to_player"
    
    @pytest.mark.unit
    def test_send_private_message_to_npc(self, chat_service, mock_game_world):
        """Test sending private message to NPC."""
        # Setup sender player
        sender_player = Mock()
        sender_player.name = "TestPlayer"
        mock_game_world.get_player.side_effect = lambda pid: sender_player if pid == "player1" else None
        
        success, message = chat_service.send_private_message("player1", "npc1", "Hello NPC!")
        
        assert success is True
        assert "Message sent to TestNPC" in message
        
        # Check that both player message and NPC response were added
        calls = mock_game_world.add_chat_message.call_args_list
        assert len(calls) == 2
        
        # First call: player's message
        player_call = calls[0]
        assert "🔒 TestPlayer" in player_call.kwargs["sender"]
        assert "Hello NPC!" in player_call.kwargs["message"]
        assert player_call.kwargs["message_type"] == "private_to_npc"
        
        # Second call: NPC response
        npc_call = calls[1]
        assert "🤖 TestNPC" in npc_call.kwargs["sender"]
        assert npc_call.kwargs["message_type"] == "private_from_npc"
    
    @pytest.mark.unit
    def test_send_private_message_sender_not_found(self, chat_service, mock_game_world):
        """Test sending private message when sender is not found."""
        mock_game_world.get_player.return_value = None
        
        success, message = chat_service.send_private_message("nonexistent", "player2", "Hello!")
        
        assert success is False
        assert "Sender not found" in message
    
    @pytest.mark.unit
    def test_send_private_message_target_not_found(self, chat_service, mock_game_world):
        """Test sending private message when target is not found."""
        sender_player = Mock()
        sender_player.name = "TestPlayer"
        mock_game_world.get_player.side_effect = lambda pid: sender_player if pid == "player1" else None
        mock_game_world.get_all_npcs.return_value = {}
        mock_game_world.npcs = {}
        
        success, message = chat_service.send_private_message("player1", "nonexistent", "Hello!")
        
        assert success is False
        assert "Target not found" in message
    
    @pytest.mark.unit
    def test_send_private_message_exception_handling(self, chat_service, mock_game_world):
        """Test exception handling in send_private_message."""
        mock_game_world.get_player.side_effect = Exception("Database error")
        
        success, message = chat_service.send_private_message("player1", "player2", "Hello!")
        
        assert success is False
        assert "Error:" in message
    
    # NPC Response Tests
    @pytest.mark.unit
    def test_npc_response_generation_personality_based(self, chat_service, mock_game_world):
        """Test NPC response generation based on personality."""
        with patch('random.choice') as mock_choice:
            mock_choice.return_value = "📚 Knowledge is power! What would you like to learn today?"
            
            response = chat_service._get_npc_response("npc1", "Hello teacher!", "player1")
            
            assert "📚 Knowledge is power!" in response
            mock_choice.assert_called_once()
    
    @pytest.mark.unit
    def test_npc_response_generation_with_addon(self, chat_service, mock_game_world):
        """Test NPC response generation with addon support."""
        # Setup addon NPC
        mock_addon = Mock()
        mock_addon.handle_command.return_value = "Custom addon response"
        mock_game_world.addon_npcs = {"npc1": mock_addon}
        
        response = chat_service._get_npc_response("npc1", "special command", "player1")
        
        assert response == "Custom addon response"
        mock_addon.handle_command.assert_called_once_with("player1", "special command")
    
    @pytest.mark.unit
    def test_npc_response_generation_addon_error(self, chat_service, mock_game_world):
        """Test NPC response when addon throws error."""
        # Setup addon NPC that throws error
        mock_addon = Mock()
        mock_addon.handle_command.side_effect = Exception("Addon error")
        mock_game_world.addon_npcs = {"npc1": mock_addon}
        
        with patch('random.choice') as mock_choice:
            mock_choice.return_value = "📚 Default response"
            response = chat_service._get_npc_response("npc1", "command", "player1")
            
            # Should fall back to default response
            assert "📚 Default response" in response
    
    @pytest.mark.unit
    def test_npc_response_generation_unknown_npc(self, chat_service, mock_game_world):
        """Test NPC response for unknown NPC."""
        response = chat_service._get_npc_response("unknown_npc", "Hello!", "player1")
        
        assert response == "I don't understand."
    
    # NPC Message Sending Tests
    @pytest.mark.unit
    def test_send_npc_message_public(self, chat_service, mock_game_world):
        """Test sending public message from NPC."""
        result = chat_service.send_npc_message("npc1", "Welcome everyone!")
        
        assert result is True
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="TestNPC",
            message="Welcome everyone!",
            message_type="npc_public",
            sender_id="npc1"
        )
    
    @pytest.mark.unit
    def test_send_npc_message_private(self, chat_service, mock_game_world):
        """Test sending private message from NPC to player."""
        result = chat_service.send_npc_message("npc1", "Secret info!", "player1")
        
        assert result is True
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="TestNPC",
            message="Secret info!",
            message_type="npc_private",
            target="player1",
            sender_id="npc1"
        )
    
    @pytest.mark.unit
    def test_send_npc_message_npc_not_found(self, chat_service, mock_game_world):
        """Test sending message from non-existent NPC."""
        result = chat_service.send_npc_message("unknown_npc", "Hello!")
        
        assert result is False
        mock_game_world.add_chat_message.assert_not_called()
    
    @pytest.mark.unit
    def test_send_npc_message_exception_handling(self, chat_service, mock_game_world):
        """Test exception handling in send_npc_message."""
        mock_game_world.add_chat_message.side_effect = Exception("Database error")
        
        result = chat_service.send_npc_message("npc1", "Hello!")
        
        assert result is False
    
    # Chat History Tests
    @pytest.mark.unit
    def test_get_chat_history_with_limit(self, chat_service, mock_game_world):
        """Test getting chat history with limit."""
        test_messages = [{"message": f"Message {i}"} for i in range(10)]
        mock_game_world.get_chat_history.return_value = test_messages
        
        result = chat_service.get_chat_history(5)
        
        assert result == test_messages
        mock_game_world.get_chat_history.assert_called_once_with(5)
    
    @pytest.mark.unit
    def test_get_chat_history_without_limit(self, chat_service, mock_game_world):
        """Test getting chat history without limit."""
        test_messages = [{"message": f"Message {i}"} for i in range(10)]
        mock_game_world.get_chat_history.return_value = test_messages
        
        result = chat_service.get_chat_history()
        
        assert result == test_messages
        mock_game_world.get_chat_history.assert_called_once_with(None)
    
    @pytest.mark.unit
    def test_get_chat_history_fallback(self, chat_service, mock_game_world):
        """Test chat history fallback when method not available."""
        # Remove the method to test fallback
        del mock_game_world.get_chat_history
        test_messages = [{"message": f"Message {i}"} for i in range(10)]
        mock_game_world.chat_messages = test_messages
        
        result = chat_service.get_chat_history(5)
        
        assert result == test_messages[-5:]
    
    @pytest.mark.unit
    def test_get_chat_history_exception_handling(self, chat_service, mock_game_world):
        """Test exception handling in get_chat_history."""
        mock_game_world.get_chat_history.side_effect = Exception("Database error")
        
        result = chat_service.get_chat_history()
        
        assert result == []
    
    # System Message Tests
    @pytest.mark.unit
    def test_add_system_message(self, chat_service, mock_game_world):
        """Test adding system message."""
        result = chat_service.add_system_message("Server restart in 5 minutes")
        
        assert result is True
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="System",
            message="Server restart in 5 minutes",
            message_type="system"
        )
    
    @pytest.mark.unit
    def test_add_system_message_exception_handling(self, chat_service, mock_game_world):
        """Test exception handling in add_system_message."""
        mock_game_world.add_chat_message.side_effect = Exception("Database error")
        
        result = chat_service.add_system_message("Test message")
        
        assert result is False
    
    # Broadcast Message Tests
    @pytest.mark.unit
    def test_broadcast_message_default_type(self, chat_service, mock_game_world):
        """Test broadcasting message with default type."""
        result = chat_service.broadcast_message("Welcome to the game!")
        
        assert result is True
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="System",
            message="📢 Welcome to the game!",
            message_type="announcement"
        )
    
    @pytest.mark.unit
    def test_broadcast_message_custom_type(self, chat_service, mock_game_world):
        """Test broadcasting message with custom type."""
        result = chat_service.broadcast_message("Event starting!", "event")
        
        assert result is True
        mock_game_world.add_chat_message.assert_called_once_with(
            sender="System",
            message="📢 Event starting!",
            message_type="event"
        )
    
    @pytest.mark.unit
    def test_broadcast_message_exception_handling(self, chat_service, mock_game_world):
        """Test exception handling in broadcast_message."""
        mock_game_world.add_chat_message.side_effect = Exception("Database error")
        
        result = chat_service.broadcast_message("Test message")
        
        assert result is False
    
    # Message Filtering Tests
    @pytest.mark.unit
    def test_filter_messages_by_type(self, chat_service, mock_game_world):
        """Test filtering messages by type."""
        test_messages = [
            {"type": "public", "message": "Hello"},
            {"type": "private", "message": "Secret"},
            {"type": "public", "message": "World"},
            {"type": "system", "message": "Info"}
        ]
        mock_game_world.get_chat_history.return_value = test_messages
        
        result = chat_service.filter_messages_by_type("public")
        
        expected = [
            {"type": "public", "message": "Hello"},
            {"type": "public", "message": "World"}
        ]
        assert result == expected
    
    @pytest.mark.unit
    def test_filter_messages_by_type_no_matches(self, chat_service, mock_game_world):
        """Test filtering messages when no matches found."""
        test_messages = [{"type": "public", "message": "Hello"}]
        mock_game_world.get_chat_history.return_value = test_messages
        
        result = chat_service.filter_messages_by_type("private")
        
        assert result == []
    
    @pytest.mark.unit
    def test_filter_messages_by_type_exception_handling(self, chat_service):
        """Test exception handling in filter_messages_by_type."""
        # Create a chat service that will cause get_chat_history to fail
        service = chat_service
        service.get_chat_history = Mock(side_effect=Exception("Error"))
        
        result = service.filter_messages_by_type("public")
        
        assert result == []
    
    # Recent Messages Tests
    @pytest.mark.unit
    def test_get_recent_messages_default_count(self, chat_service):
        """Test getting recent messages with default count."""
        test_messages = [{"message": f"Message {i}"} for i in range(15)]
        
        with patch.object(chat_service, 'get_chat_history', return_value=test_messages) as mock_history:
            result = chat_service.get_recent_messages()
            
            mock_history.assert_called_once_with(limit=10)
            assert result == test_messages
    
    @pytest.mark.unit
    def test_get_recent_messages_custom_count(self, chat_service):
        """Test getting recent messages with custom count."""
        test_messages = [{"message": f"Message {i}"} for i in range(15)]
        
        with patch.object(chat_service, 'get_chat_history', return_value=test_messages) as mock_history:
            result = chat_service.get_recent_messages(5)
            
            mock_history.assert_called_once_with(limit=5)
            assert result == test_messages


class TestChatServicePerformance:
    """Performance and stress tests for ChatService."""
    
    @pytest.fixture
    def performance_setup(self):
        """Setup for performance testing."""
        mock_world = Mock(spec=IGameWorld)
        mock_world.chat_messages = []
        mock_world.add_chat_message = Mock()
        mock_world.get_player = Mock(return_value=Mock(name="TestPlayer"))
        
        service = ChatService(mock_world, None)
        return service, mock_world
    
    @pytest.mark.performance
    def test_multiple_public_messages_performance(self, performance_setup):
        """Test performance of sending multiple public messages."""
        service, mock_world = performance_setup
        
        start_time = time.time()
        
        # Send 100 messages
        for i in range(100):
            result = service.send_public_message("player1", f"Message {i}")
            assert result is True
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete within reasonable time (adjust threshold as needed)
        assert duration < 1.0  # 1 second for 100 messages
        assert mock_world.add_chat_message.call_count == 100
    
    @pytest.mark.performance
    def test_chat_history_retrieval_performance(self, performance_setup):
        """Test performance of chat history retrieval."""
        service, mock_world = performance_setup
        
        # Mock large message history
        large_history = [{"message": f"Message {i}"} for i in range(1000)]
        mock_world.get_chat_history = Mock(return_value=large_history)
        
        start_time = time.time()
        
        # Retrieve history multiple times
        for _ in range(50):
            result = service.get_chat_history(10)
            assert len(result) == 1000
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete within reasonable time
        assert duration < 0.5  # 0.5 seconds for 50 retrievals


class TestChatServiceIntegration:
    """Integration tests for ChatService with other components."""
    
    @pytest.fixture
    def integration_setup(self):
        """Setup for integration testing."""
        mock_world = Mock()  # Remove spec to allow any attribute
        mock_world.chat_messages = []
        mock_world.npcs = {
            "donald": {"name": "Donald", "personality": "comedian"},
            "merchant": {"name": "ShopKeeper", "personality": "merchant"}
        }
        mock_world.addon_npcs = {}
          # Setup realistic player
        mock_player = Mock()
        mock_player.name = "TestPlayer"
        mock_player.id = "player1"
        
        # Configure get_player to return player only for player1, None for NPCs
        def get_player_mock(player_id):
            if player_id == "player1":
                return mock_player
            return None
        
        mock_world.get_player.side_effect = get_player_mock
        mock_world.get_all_npcs.return_value = mock_world.npcs
        
        # Setup message storage
        stored_messages = []
        def store_message(**kwargs):
            stored_messages.append(kwargs)
        mock_world.add_chat_message.side_effect = store_message
        
        mock_plugin_service = Mock()
        mock_plugin_service.loaded_plugins = {}
        
        service = ChatService(mock_world, mock_plugin_service)
        return service, mock_world, stored_messages
    
    @pytest.mark.integration
    def test_complete_chat_workflow(self, integration_setup):
        """Test complete chat workflow from public to private messages."""
        service, mock_world, stored_messages = integration_setup
        
        # 1. Send public message
        result = service.send_public_message("player1", "Hello everyone!")
        assert result is True
        assert len(stored_messages) == 1
        assert stored_messages[0]["message_type"] == "public"
        
        # 2. Send private message to NPC
        success, msg = service.send_private_message("player1", "donald", "Tell me a joke!")
        assert success is True
        assert "Donald" in msg
        assert len(stored_messages) == 3  # Player message + NPC response
        
        # 3. Add system message
        result = service.add_system_message("Server maintenance in 10 minutes")
        assert result is True
        assert len(stored_messages) == 4
        assert stored_messages[-1]["message_type"] == "system"
        
        # 4. Broadcast announcement
        result = service.broadcast_message("Event starting soon!")
        assert result is True
        assert len(stored_messages) == 5
        assert "📢" in stored_messages[-1]["message"]
    
    @pytest.mark.integration
    def test_npc_conversation_flow(self, integration_setup):
        """Test realistic NPC conversation flow."""
        service, mock_world, stored_messages = integration_setup
        
        # Send multiple messages to the same NPC
        messages = [
            "Hello Donald!",
            "How are you today?",
            "Tell me something funny!"
        ]
        
        for msg in messages:
            success, response = service.send_private_message("player1", "donald", msg)
            assert success is True
            assert "Donald" in response
        
        # Should have 6 messages total (3 player + 3 NPC responses)
        assert len(stored_messages) == 6
        
        # Check message types alternate correctly
        assert stored_messages[0]["message_type"] == "private_to_npc"
        assert stored_messages[1]["message_type"] == "private_from_npc"
        assert stored_messages[2]["message_type"] == "private_to_npc"
        assert stored_messages[3]["message_type"] == "private_from_npc"
    
    @pytest.mark.integration
    def test_plugin_integration_with_commands(self, integration_setup):
        """Test plugin integration with command processing."""
        service, mock_world, stored_messages = integration_setup
        
        # Setup enhanced chat plugin
        mock_plugin = Mock()
        mock_plugin.is_enabled.return_value = True
        mock_plugin.process_message.return_value = {
            'is_command': True,
            'command_response': "Current server time: 15:30",
            'valid': True
        }
        
        service.plugin_service.loaded_plugins = {"enhanced_chat": mock_plugin}
        
        # Send command
        result = service.send_public_message("player1", "/time")
        assert result is True
        
        # Should have system response
        assert len(stored_messages) == 1
        assert stored_messages[0]["sender"] == "System"
        assert "15:30" in stored_messages[0]["message"]
        assert stored_messages[0]["message_type"] == "system"


class TestChatServiceErrorHandling:
    """Error handling and edge case tests for ChatService."""
    
    @pytest.fixture
    def error_test_setup(self):
        """Setup for error testing."""
        mock_world = Mock(spec=IGameWorld)
        service = ChatService(mock_world, None)
        return service, mock_world
    
    @pytest.mark.unit
    def test_handle_empty_messages(self, error_test_setup):
        """Test handling of empty or None messages."""
        service, mock_world = error_test_setup
        mock_world.get_player.return_value = Mock(name="TestPlayer")
        mock_world.add_chat_message = Mock()
        
        # Test empty string
        result = service.send_public_message("player1", "")
        assert result is True  # Service handles empty messages gracefully
        
        # Test whitespace only
        result = service.send_public_message("player1", "   ")
        assert result is True
    
    @pytest.mark.unit
    def test_handle_none_values(self, error_test_setup):
        """Test handling of None values in parameters."""
        service, mock_world = error_test_setup
        
        # Test None message
        try:
            result = service.send_public_message("player1", None)
            # Should either handle gracefully or raise appropriate error
            assert result in [True, False]
        except (TypeError, AttributeError):
            # Expected for None message
            pass
    
    @pytest.mark.unit
    def test_database_connection_errors(self, error_test_setup):
        """Test handling of database/storage connection errors."""
        service, mock_world = error_test_setup
        
        # Simulate database errors
        mock_world.get_player.side_effect = Exception("Database connection lost")
        mock_world.add_chat_message.side_effect = Exception("Database connection lost")
        
        # All operations should handle errors gracefully
        result = service.send_public_message("player1", "Hello!")
        assert result is False
        
        success, msg = service.send_private_message("player1", "player2", "Hello!")
        assert success is False
        assert "Error:" in msg
        
        result = service.add_system_message("Test")
        assert result is False
    
    @pytest.mark.unit
    def test_concurrent_access_safety(self, error_test_setup):
        """Test thread safety of chat operations."""
        service, mock_world = error_test_setup
        mock_world.get_player.return_value = Mock(name="TestPlayer")
        mock_world.add_chat_message = Mock()
        
        import threading
        import time
        
        results = []
        errors = []
        
        def send_messages(thread_id):
            try:
                for i in range(10):
                    result = service.send_public_message(f"player{thread_id}", f"Message {i}")
                    results.append(result)
                    time.sleep(0.001)  # Small delay to encourage concurrency
            except Exception as e:
                errors.append(e)
        
        # Start multiple threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=send_messages, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Check results
        assert len(errors) == 0  # No errors should occur
        assert len(results) == 50  # 5 threads × 10 messages
        assert all(r is True for r in results)  # All should succeed
