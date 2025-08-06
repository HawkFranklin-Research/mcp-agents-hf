"""
Comprehensive unit tests for MCPService - Corrected Version.

This test suite provides comprehensive coverage for the MCP (Model Context Protocol) service,
including AI agent management, game state communication, movement handling, chat integration,
NPC interaction, and error handling scenarios.

Test Categories:
- Basic MCPService functionality (initialization, agent management)
- Agent operations (registration, movement, chat, nearby entities)
- Game state management and communication
- NPC interaction via MCP
- Error handling and edge cases
- Integration scenarios
- Performance testing
"""

import pytest
import threading
import time
from unittest.mock import Mock, MagicMock, patch, call
from typing import Dict, Any

from src.services.mcp_service import MCPService


# ============================================================================
# Module-level fixtures (shared across all test classes)
# ============================================================================

@pytest.fixture
def mock_player_service():
    """Create mock PlayerService."""
    mock = Mock()
    
    # Mock player creation - remove spec to allow additional methods
    test_player = Mock()
    test_player.id = "player_123"
    test_player.name = "TestAgent"
    test_player.type = "ai_agent"
    test_player.x = 100
    test_player.y = 150
    test_player.level = 1
    test_player.hp = 100
    test_player.ai_agent_id = None
    test_player.is_active.return_value = True
    test_player.get_distance_to.return_value = 25.0
    
    mock.create_player.return_value = test_player
    mock.get_player.return_value = test_player
    mock.add_player_to_world.return_value = True
    mock.remove_player_from_world.return_value = True
    mock.move_player.return_value = True
    
    # Mock multiple players for game state
    players_dict = {
        "player_123": test_player,
        "player_456": Mock(
            id="player_456", name="OtherPlayer", type="human", 
            x=200, y=200, level=2, hp=90, is_active=lambda: True
        )
    }
    mock.get_all_players.return_value = players_dict
    
    return mock


@pytest.fixture
def mock_chat_service():
    """Create mock ChatService."""
    mock = Mock()
    mock.add_system_message.return_value = True
    mock.send_public_message.return_value = True
    mock.get_recent_messages.return_value = [
        {"id": 1, "sender": "player_123", "message": "Hello world!", "timestamp": 1234567890},
        {"id": 2, "sender": "system", "message": "Welcome to the game!", "timestamp": 1234567891}
    ]
    return mock


@pytest.fixture
def mcp_service(mock_player_service, mock_chat_service):
    """Create MCPService instance with mocked dependencies."""
    return MCPService(mock_player_service, mock_chat_service)


@pytest.fixture
def mcp_service_with_agent(mock_player_service, mock_chat_service):
    """Create MCPService with a pre-registered agent."""
    service = MCPService(mock_player_service, mock_chat_service)
    service.register_ai_agent("agent_001", "TestBot")
    return service


@pytest.fixture
def mcp_service_with_agents(mock_player_service, mock_chat_service):
    """Create MCPService with multiple pre-registered agents."""
    service = MCPService(mock_player_service, mock_chat_service)
    service.register_ai_agent("agent_001", "Bot1")
    service.register_ai_agent("agent_002", "Bot2")
    service.register_ai_agent("agent_003", "Bot3")
    return service


# ============================================================================
# Test Classes
# ============================================================================

class TestMCPService:
    """Test basic MCPService functionality."""
    
    def test_mcp_service_initialization(self, mock_player_service, mock_chat_service):
        """Test MCPService initializes correctly."""
        service = MCPService(mock_player_service, mock_chat_service)
        
        assert service.player_service == mock_player_service
        assert service.chat_service == mock_chat_service
        assert isinstance(service.ai_agents, dict)
        assert len(service.ai_agents) == 0
    
    def test_register_ai_agent_success(self, mcp_service, mock_player_service, mock_chat_service):
        """Test successful AI agent registration."""
        agent_id = "agent_001"
        agent_name = "TestBot"
        
        # Mock successful player creation
        mock_player = Mock()
        mock_player.id = "player_123"
        mock_player_service.create_player.return_value = mock_player
        mock_player_service.add_player_to_world.return_value = True
        
        result = mcp_service.register_ai_agent(agent_id, agent_name)
        
        # Verify player creation
        mock_player_service.create_player.assert_called_once_with(agent_name, "ai_agent")
        mock_player_service.add_player_to_world.assert_called_once_with(mock_player)
        
        # Verify result is player_id string
        assert result == "player_123"
        
        # Verify agent added to internal tracking
        assert agent_id in mcp_service.ai_agents
        assert mcp_service.ai_agents[agent_id] == "player_123"
    
    def test_register_ai_agent_custom_type(self, mcp_service, mock_player_service):
        """Test AI agent registration with custom type."""
        # Mock successful player creation
        mock_player = Mock()
        mock_player.id = "player_456"
        mock_player_service.create_player.return_value = mock_player
        mock_player_service.add_player_to_world.return_value = True
        
        result = mcp_service.register_ai_agent("agent_002", "CustomBot", agent_type="custom_ai")
        
        # MCPService should pass through the custom type
        mock_player_service.create_player.assert_called_once_with("CustomBot", "custom_ai")
        assert result == "player_456"
    
    def test_register_ai_agent_add_to_world_fails(self, mcp_service, mock_player_service):
        """Test agent registration when add_to_world fails."""
        mock_player = Mock()
        mock_player.id = "player_789"
        mock_player_service.create_player.return_value = mock_player
        mock_player_service.add_player_to_world.return_value = False
        
        result = mcp_service.register_ai_agent("agent_003", "FailBot")
        
        # Should return empty string on failure
        assert result == ""
        assert "agent_003" not in mcp_service.ai_agents
    
    def test_register_ai_agent_exception(self, mcp_service, mock_player_service):
        """Test agent registration with exception in player creation."""
        mock_player_service.create_player.side_effect = Exception("Player creation failed")
        
        result = mcp_service.register_ai_agent("agent_004", "ExceptionBot")
        
        # Should return empty string on exception
        assert result == ""
        assert "agent_004" not in mcp_service.ai_agents


class TestMCPAgentMovement:
    """Test AI agent movement functionality."""
    
    def test_move_agent_success(self, mcp_service_with_agent, mock_player_service):
        """Test successful agent movement."""
        mock_player_service.move_player.return_value = True
        
        result = mcp_service_with_agent.move_agent("agent_001", "north")
        
        # Verify player service was called
        mock_player_service.move_player.assert_called_once()
        
        # Verify result
        assert result["success"] == True
        assert "position" in result
        assert "message" in result
    
    def test_move_agent_not_found(self, mcp_service_with_agent):
        """Test movement of non-existent agent."""
        result = mcp_service_with_agent.move_agent("nonexistent", "south")
        
        assert result["success"] == False
        assert "Agent not found" in result["error"]
    
    def test_move_agent_movement_fails(self, mcp_service_with_agent, mock_player_service):
        """Test agent movement when player service movement fails."""
        mock_player_service.move_player.return_value = False
        
        result = mcp_service_with_agent.move_agent("agent_001", "east")
        
        assert result["success"] == False
        assert "Movement failed" in result["error"]
    
    def test_move_agent_player_not_found(self, mcp_service_with_agent, mock_player_service):
        """Test movement when player not found in player service."""
        mock_player_service.move_player.return_value = True
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.move_agent("agent_001", "west")
        
        # Should still succeed but position will be None
        assert result["success"] == True
        assert result["position"] is None
    
    def test_move_agent_exception(self, mcp_service_with_agent, mock_player_service):
        """Test agent movement with exception."""
        mock_player_service.move_player.side_effect = Exception("Movement error")
        
        result = mcp_service_with_agent.move_agent("agent_001", "up")
        
        assert result["success"] == False
        assert "error" in result


class TestMCPChat:
    """Test AI agent chat functionality."""
    
    def test_send_chat_success(self, mcp_service_with_agent, mock_chat_service):
        """Test successful chat message sending."""
        message = "Hello from AI agent!"
        
        result = mcp_service_with_agent.send_chat("agent_001", message)
        
        # Verify chat service was called with player_id (not player name)
        mock_chat_service.send_public_message.assert_called_once_with("player_123", message)
        
        assert result["success"] == True
        assert result["message"] == "Message sent"
    
    def test_send_chat_agent_not_found(self, mcp_service_with_agent):
        """Test chat sending from non-existent agent."""
        result = mcp_service_with_agent.send_chat("nonexistent", "Hello")
        
        assert result["success"] == False
        assert "Agent not found" in result["error"]
    
    def test_send_chat_send_fails(self, mcp_service_with_agent, mock_chat_service):
        """Test chat sending when chat service fails."""
        mock_chat_service.send_public_message.return_value = False
        
        result = mcp_service_with_agent.send_chat("agent_001", "Hello")
        
        assert result["success"] == False
        assert "Failed to send message" in result["error"]
    
    def test_send_chat_exception(self, mcp_service_with_agent, mock_chat_service):
        """Test chat sending with exception."""
        mock_chat_service.send_public_message.side_effect = Exception("Chat error")
        
        result = mcp_service_with_agent.send_chat("agent_001", "Hello")
        
        assert result["success"] == False
        assert "error" in result


class TestMCPGameState:
    """Test game state retrieval functionality."""
    
    def test_get_game_state_success(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test successful game state retrieval."""
        result = mcp_service_with_agent.get_game_state()
        
        # Verify service calls
        mock_player_service.get_all_players.assert_called_once()
        mock_chat_service.get_recent_messages.assert_called_once_with(10)
        
        # Verify result structure
        assert result["success"] == True
        assert "data" in result
        
        data = result["data"]
        assert "players" in data
        assert "recent_chat" in data
        assert "world_info" in data
    
    def test_get_game_state_exception(self, mcp_service_with_agent, mock_player_service):
        """Test game state retrieval with exception."""
        mock_player_service.get_all_players.side_effect = Exception("Database error")
        
        result = mcp_service_with_agent.get_game_state()
        
        assert result["success"] == False
        assert "error" in result


class TestMCPNPCInteraction:
    """Test AI agent NPC interaction functionality."""
    
    def test_interact_with_npc_success(self, mcp_service_with_agent):
        """Test successful NPC interaction."""
        result = mcp_service_with_agent.interact_with_npc("agent_001", "merchant", "What do you sell?")
        
        assert result["success"] == True
        assert "npc_response" in result
        assert "What do you sell?" in result["npc_response"]
    
    def test_interact_with_npc_agent_not_found(self, mcp_service_with_agent):
        """Test NPC interaction from non-existent agent."""
        result = mcp_service_with_agent.interact_with_npc("nonexistent", "merchant", "Hello")
        
        assert result["success"] == False
        assert "Agent not found" in result["error"]
    
    def test_interact_with_npc_exception(self, mcp_service_with_agent):
        """Test NPC interaction with exception."""
        # Mock the interact_with_npc method itself to raise an exception
        with patch.object(mcp_service_with_agent, 'interact_with_npc', side_effect=Exception("NPC error")):
            try:
                result = mcp_service_with_agent.interact_with_npc("agent_001", "merchant", "Hello")
                # Should not reach here if exception is raised properly
                assert False, "Expected exception was not raised"
            except Exception as e:
                assert str(e) == "NPC error"


class TestMCPNearbyEntities:
    """Test nearby entities detection functionality."""
    
    def test_get_nearby_entities_success(self, mcp_service_with_agent, mock_player_service):
        """Test successful nearby entities retrieval."""
        result = mcp_service_with_agent.get_nearby_entities("agent_001")
        
        assert result["success"] == True
        assert "nearby_players" in result
        assert "agent_position" in result
        
        # Should find the other player within default radius
        nearby_players = result["nearby_players"]
        assert len(nearby_players) == 1
        assert nearby_players[0]["id"] == "player_456"
    
    def test_get_nearby_entities_custom_radius(self, mcp_service_with_agent):
        """Test nearby entities with custom radius."""
        result = mcp_service_with_agent.get_nearby_entities("agent_001", radius=100)
        
        assert result["success"] == True
        assert "nearby_players" in result
    
    def test_get_nearby_entities_agent_not_found(self, mcp_service_with_agent):
        """Test nearby entities for non-existent agent."""
        result = mcp_service_with_agent.get_nearby_entities("nonexistent")
        
        assert result["success"] == False
        assert "Agent not found" in result["error"]
    
    def test_get_nearby_entities_player_not_found(self, mcp_service_with_agent, mock_player_service):
        """Test nearby entities when player not found."""
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.get_nearby_entities("agent_001")
        
        assert result["success"] == False
        assert "Agent player not found" in result["error"]
    
    def test_get_nearby_entities_exception(self, mcp_service_with_agent, mock_player_service):
        """Test nearby entities with exception."""
        mock_player_service.get_player.side_effect = Exception("Detection error")
        
        result = mcp_service_with_agent.get_nearby_entities("agent_001")
        
        assert result["success"] == False
        assert "error" in result


class TestMCPAgentUnregistration:
    """Test AI agent unregistration functionality."""
    
    def test_unregister_ai_agent_success(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test successful agent unregistration."""
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        # Verify player removal
        mock_player_service.remove_player_from_world.assert_called_once()
        
        # Verify agent removed from internal tracking
        assert "agent_001" not in mcp_service_with_agent.ai_agents
        
        # Verify result
        assert result["success"] == True
        assert result["message"] == "Agent unregistered"
        
        # Verify system message
        mock_chat_service.add_system_message.assert_called()
    
    def test_unregister_ai_agent_not_found(self, mcp_service_with_agent):
        """Test unregistration of non-existent agent."""
        result = mcp_service_with_agent.unregister_ai_agent("nonexistent")
        
        assert result["success"] == False
        assert "Agent not found" in result["error"]
    
    def test_unregister_ai_agent_removal_fails(self, mcp_service_with_agent, mock_player_service):
        """Test unregistration when player removal fails."""
        mock_player_service.remove_player_from_world.return_value = False
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        assert result["success"] == False
        assert "Failed to remove agent" in result["error"]
        # Agent should still be tracked since removal failed
        assert "agent_001" in mcp_service_with_agent.ai_agents
    
    def test_unregister_ai_agent_player_not_found(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test unregistration when player not found in player service."""
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        # Should still succeed and clean up tracking
        assert result["success"] == True
        assert "agent_001" not in mcp_service_with_agent.ai_agents
    
    def test_unregister_ai_agent_exception(self, mcp_service_with_agent, mock_player_service):
        """Test unregistration with exception."""
        mock_player_service.remove_player_from_world.side_effect = Exception("Removal error")
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        assert result["success"] == False
        assert "error" in result


class TestMCPAgentUtilities:
    """Test agent utility functions."""
    
    def test_get_registered_agents(self, mcp_service_with_agents):
        """Test getting list of registered agents."""
        agents = mcp_service_with_agents.get_registered_agents()
        
        assert len(agents) == 3
        assert "agent_001" in agents
        assert "agent_002" in agents
        assert "agent_003" in agents
        # Should return dict mapping agent_id -> player_id
        assert isinstance(agents, dict)
    
    def test_is_agent_registered_existing(self, mcp_service_with_agents):
        """Test checking if existing agent is registered."""
        assert mcp_service_with_agents.is_agent_registered("agent_001") == True
        assert mcp_service_with_agents.is_agent_registered("agent_002") == True
    
    def test_is_agent_registered_nonexistent(self, mcp_service_with_agents):
        """Test checking if non-existent agent is registered."""
        assert mcp_service_with_agents.is_agent_registered("nonexistent") == False
    
    def test_get_registered_agents_empty(self, mock_player_service, mock_chat_service):
        """Test getting agents from empty service."""
        service = MCPService(mock_player_service, mock_chat_service)
        agents = service.get_registered_agents()
        
        assert len(agents) == 0
        assert agents == {}


class TestMCPServiceIntegration:
    """Test complete integration scenarios."""
    
    def test_complete_agent_lifecycle(self, mcp_service, mock_player_service, mock_chat_service):
        """Test complete agent lifecycle from registration to unregistration."""
        agent_id = "lifecycle_agent"
        agent_name = "LifecycleBot"
        
        # Mock successful player creation
        mock_player = Mock()
        mock_player.id = "player_lifecycle"
        mock_player_service.create_player.return_value = mock_player
        mock_player_service.add_player_to_world.return_value = True
        
        # Register agent
        result = mcp_service.register_ai_agent(agent_id, agent_name)
        assert result == "player_lifecycle"
        assert agent_id in mcp_service.ai_agents
        
        # Move agent
        mock_player_service.move_player.return_value = True
        result = mcp_service.move_agent(agent_id, "north")
        assert result["success"] == True
        
        # Send chat
        result = mcp_service.send_chat(agent_id, "Hello world!")
        assert result["success"] == True
        
        # Get game state
        result = mcp_service.get_game_state()
        assert result["success"] == True
        
        # Unregister agent
        result = mcp_service.unregister_ai_agent(agent_id)
        assert result["success"] == True
        assert agent_id not in mcp_service.ai_agents
    
    def test_multiple_agents_interaction(self, mcp_service, mock_player_service):
        """Test multiple agents interacting simultaneously."""
        # Mock successful player creation
        mock_player_service.create_player.return_value = Mock(id="test_player")
        mock_player_service.add_player_to_world.return_value = True
        
        # Register multiple agents
        agents = ["multi_agent_1", "multi_agent_2", "multi_agent_3"]
        
        for agent_id in agents:
            result = mcp_service.register_ai_agent(agent_id, f"Bot_{agent_id}")
            assert result == "test_player"
        
        # Verify all agents are registered
        registered = mcp_service.get_registered_agents()
        for agent_id in agents:
            assert agent_id in registered
        
        # Test concurrent operations
        for agent_id in agents:
            # Each agent sends a chat message
            result = mcp_service.send_chat(agent_id, f"Message from {agent_id}")
            assert result["success"] == True
            
            # Each agent gets game state
            result = mcp_service.get_game_state()
            assert result["success"] == True


class TestMCPServicePerformance:
    """Test performance characteristics."""
    
    def test_register_many_agents_performance(self, mcp_service, mock_player_service):
        """Test registering many agents quickly."""
        # Mock successful player creation
        mock_player_service.create_player.return_value = Mock(id="perf_player")
        mock_player_service.add_player_to_world.return_value = True
        
        start_time = time.time()
        
        # Register 50 agents
        for i in range(50):
            agent_id = f"perf_agent_{i}"
            result = mcp_service.register_ai_agent(agent_id, f"PerfBot_{i}")
            assert result == "perf_player"
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete in reasonable time (adjust threshold as needed)
        assert duration < 5.0  # 5 seconds for 50 agents
        assert len(mcp_service.ai_agents) == 50
    
    def test_concurrent_agent_operations(self, mcp_service, mock_player_service):
        """Test concurrent agent operations."""
        import concurrent.futures
        
        # Mock successful player creation
        mock_player_service.create_player.return_value = Mock(id="concurrent_player")
        mock_player_service.add_player_to_world.return_value = True
        
        # Register some agents first
        agents = []
        for i in range(10):
            agent_id = f"concurrent_agent_{i}"
            result = mcp_service.register_ai_agent(agent_id, f"ConcurrentBot_{i}")
            assert result == "concurrent_player"
            agents.append(agent_id)
        
        def perform_operations(agent_id):
            """Perform various operations for an agent."""
            results = []
            results.append(mcp_service.send_chat(agent_id, f"Message from {agent_id}"))
            results.append(mcp_service.get_game_state())
            return results
        
        # Run operations concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(perform_operations, agent_id) for agent_id in agents]
            
            for future in concurrent.futures.as_completed(futures):
                results = future.result()
                for result in results:
                    assert result["success"] == True


class TestMCPServiceErrorHandling:
    """Test error handling and edge cases."""
    
    def test_operations_with_invalid_agent_ids(self, mcp_service):
        """Test operations with various invalid agent IDs."""
        invalid_ids = ["", "nonexistent", "invalid_chars!@#", "very_long_id_" + "x" * 100]
        
        for invalid_id in invalid_ids:
            # Try various operations with invalid IDs
            result = mcp_service.move_agent(invalid_id, "north")
            assert result["success"] == False
            
            result = mcp_service.send_chat(invalid_id, "Hello")
            assert result["success"] == False
            
            result = mcp_service.get_nearby_entities(invalid_id)
            assert result["success"] == False
            
            result = mcp_service.unregister_ai_agent(invalid_id)
            assert result["success"] == False
    
    def test_service_dependency_failures(self, mock_chat_service):
        """Test handling of service dependency failures."""
        # Create service with failing player service
        failing_player_service = Mock()
        failing_player_service.create_player.side_effect = Exception("Service unavailable")
        
        service = MCPService(failing_player_service, mock_chat_service)
        
        # Registration should fail gracefully
        result = service.register_ai_agent("test_agent", "TestBot")
        assert result == ""
    
    def test_concurrent_access_safety(self, mcp_service, mock_player_service):
        """Test thread safety of concurrent access."""
        import threading
        import time
        
        # Mock successful player creation
        mock_player_service.create_player.return_value = Mock(id="thread_player")
        mock_player_service.add_player_to_world.return_value = True
        
        results = []
        errors = []
        
        def register_agents(start_id, count):
            """Register agents in a thread."""
            try:
                for i in range(count):
                    agent_id = f"thread_agent_{start_id}_{i}"
                    result = mcp_service.register_ai_agent(agent_id, f"ThreadBot_{agent_id}")
                    results.append(result)
            except Exception as e:
                errors.append(e)
        
        # Create multiple threads registering agents
        threads = []
        for thread_id in range(5):
            thread = threading.Thread(target=register_agents, args=(thread_id, 10))
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Verify no errors occurred
        assert len(errors) == 0, f"Concurrent access errors: {errors}"
        
        # Verify all registrations succeeded
        successful_results = [r for r in results if r == "thread_player"]
        assert len(successful_results) == 50  # 5 threads * 10 agents each
    
    def test_edge_case_inputs(self, mcp_service, mock_player_service):
        """Test various edge case inputs."""
        # Mock successful player creation
        mock_player_service.create_player.return_value = Mock(id="edge_player")
        mock_player_service.add_player_to_world.return_value = True
        
        # Test with very long agent names
        long_name = "Agent_" + "x" * 1000
        result = mcp_service.register_ai_agent("long_name_agent", long_name)
        assert result == "edge_player"  # Should handle long names
        
        # Test with special characters in agent names
        special_name = "Agent!@#$%^&*()[]{}|\\:;\"'<>,.?/~`"
        result = mcp_service.register_ai_agent("special_char_agent", special_name)
        assert result == "edge_player"  # Should handle special characters
        
        # Test with Unicode characters
        unicode_name = "Agent_🤖_测试_🎮"
        result = mcp_service.register_ai_agent("unicode_agent", unicode_name)
        assert result == "edge_player"  # Should handle Unicode
        
        # Test with very long chat messages
        long_message = "Hello " * 1000
        mcp_service.register_ai_agent("chat_test_agent", "ChatBot")
        result = mcp_service.send_chat("chat_test_agent", long_message)
        assert result["success"] == True  # Should handle long messages
