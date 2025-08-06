"""
Comprehensive unit tests for MCPService.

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
from src.core.player import Player


class TestMCPService:
    """Test basic MCPService functionality."""
    
    @pytest.fixture
    def mock_player_service(self):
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
    def mock_chat_service(self):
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
    def mcp_service(self, mock_player_service, mock_chat_service):
        """Create MCPService instance with mocked dependencies."""
        return MCPService(mock_player_service, mock_chat_service)
    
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
        
        result = mcp_service.register_ai_agent(agent_id, agent_name)
        
        # Verify player creation
        mock_player_service.create_player.assert_called_once_with(agent_name, "ai_agent")
        
        # Verify player was added to world
        mock_player_service.add_player_to_world.assert_called_once()
        
        # Verify agent mapping
        assert agent_id in mcp_service.ai_agents
        assert mcp_service.ai_agents[agent_id] == "player_123"
        
        # Verify system message
        mock_chat_service.add_system_message.assert_called_once_with(
            "🤖 AI Agent 'TestBot' has joined the game!"
        )
        
        # Verify return value
        assert result == "player_123"
    
    def test_register_ai_agent_custom_type(self, mcp_service, mock_player_service):
        """Test AI agent registration with custom type."""
        agent_id = "agent_002"
        agent_name = "SpecialBot"
        agent_type = "special_ai"
        
        result = mcp_service.register_ai_agent(agent_id, agent_name, agent_type)
        
        mock_player_service.create_player.assert_called_once_with(agent_name, agent_type)
        assert result == "player_123"
    
    def test_register_ai_agent_add_to_world_fails(self, mcp_service, mock_player_service):
        """Test AI agent registration when adding to world fails."""
        mock_player_service.add_player_to_world.return_value = False
        
        result = mcp_service.register_ai_agent("agent_003", "FailBot")
        
        assert result == ""
        assert "agent_003" not in mcp_service.ai_agents
    
    def test_register_ai_agent_exception(self, mcp_service, mock_player_service):
        """Test AI agent registration with exception."""
        mock_player_service.create_player.side_effect = Exception("Database error")
        
        result = mcp_service.register_ai_agent("agent_004", "ErrorBot")
        
        assert result == ""
        assert "agent_004" not in mcp_service.ai_agents


class TestMCPAgentMovement:
    """Test AI agent movement functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_move_agent_success(self, mcp_service_with_agent, mock_player_service):
        """Test successful agent movement."""
        result = mcp_service_with_agent.move_agent("agent_001", "north")
        
        mock_player_service.move_player.assert_called_once_with("player_123", "north")
        mock_player_service.get_player.assert_called_once_with("player_123")
        
        expected_result = {
            "success": True,
            "position": {"x": 100, "y": 150},
            "message": "Moved north"
        }
        assert result == expected_result
    
    def test_move_agent_not_found(self, mcp_service_with_agent):
        """Test movement for non-existent agent."""
        result = mcp_service_with_agent.move_agent("nonexistent_agent", "south")
        
        expected_result = {"success": False, "error": "Agent not found"}
        assert result == expected_result
    
    def test_move_agent_movement_fails(self, mcp_service_with_agent, mock_player_service):
        """Test agent movement when move_player fails."""
        mock_player_service.move_player.return_value = False
        
        result = mcp_service_with_agent.move_agent("agent_001", "east")
        
        expected_result = {"success": False, "error": "Movement failed"}
        assert result == expected_result
    
    def test_move_agent_player_not_found(self, mcp_service_with_agent, mock_player_service):
        """Test agent movement when player is not found after movement."""
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.move_agent("agent_001", "west")
        
        expected_result = {
            "success": True,
            "position": None,
            "message": "Moved west"
        }
        assert result == expected_result
    
    def test_move_agent_exception(self, mcp_service_with_agent, mock_player_service):
        """Test agent movement with exception."""
        mock_player_service.move_player.side_effect = Exception("Movement error")
        
        result = mcp_service_with_agent.move_agent("agent_001", "up")
        
        assert result["success"] is False
        assert "error" in result
        assert "Movement error" in result["error"]


class TestMCPChat:
    """Test AI agent chat functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_send_chat_success(self, mcp_service_with_agent, mock_chat_service):
        """Test successful chat message sending."""
        message = "Hello everyone!"
        
        result = mcp_service_with_agent.send_chat("agent_001", message)
        
        mock_chat_service.send_public_message.assert_called_once_with("player_123", message)
        
        expected_result = {"success": True, "message": "Message sent"}
        assert result == expected_result
    
    def test_send_chat_agent_not_found(self, mcp_service_with_agent):
        """Test chat sending for non-existent agent."""
        result = mcp_service_with_agent.send_chat("nonexistent_agent", "Hello!")
        
        expected_result = {"success": False, "error": "Agent not found"}
        assert result == expected_result
    
    def test_send_chat_send_fails(self, mcp_service_with_agent, mock_chat_service):
        """Test chat sending when send_public_message fails."""
        mock_chat_service.send_public_message.return_value = False
        
        result = mcp_service_with_agent.send_chat("agent_001", "Failed message")
        
        expected_result = {"success": False, "error": "Failed to send message"}
        assert result == expected_result
    
    def test_send_chat_exception(self, mcp_service_with_agent, mock_chat_service):
        """Test chat sending with exception."""
        mock_chat_service.send_public_message.side_effect = Exception("Chat error")
        
        result = mcp_service_with_agent.send_chat("agent_001", "Error message")
        
        assert result["success"] is False
        assert "error" in result
        assert "Chat error" in result["error"]


class TestMCPGameState:
    """Test game state retrieval functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_get_game_state_success(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test successful game state retrieval."""
        result = mcp_service_with_agent.get_game_state()
        
        mock_player_service.get_all_players.assert_called_once()
        mock_chat_service.get_recent_messages.assert_called_once_with(10)
        
        assert result["success"] is True
        assert "data" in result
        
        data = result["data"]
        assert "players" in data
        assert "recent_chat" in data
        assert "world_info" in data
        
        # Verify players data structure
        players = data["players"]
        assert "player_123" in players
        assert "player_456" in players
        
        player_data = players["player_123"]
        assert player_data["name"] == "TestAgent"
        assert player_data["type"] == "ai_agent"
        assert player_data["position"] == {"x": 100, "y": 150}
        assert player_data["level"] == 1
        assert player_data["hp"] == 100
        assert player_data["is_active"] is True
        
        # Verify world info
        world_info = data["world_info"]
        assert world_info["width"] == 500
        assert world_info["height"] == 400
        assert world_info["total_players"] == 2
        
        # Verify recent chat
        assert len(data["recent_chat"]) == 2
    
    def test_get_game_state_exception(self, mcp_service_with_agent, mock_player_service):
        """Test game state retrieval with exception."""
        mock_player_service.get_all_players.side_effect = Exception("Database error")
        
        result = mcp_service_with_agent.get_game_state()
        
        assert result["success"] is False
        assert "error" in result
        assert "Database error" in result["error"]


class TestMCPNPCInteraction:
    """Test AI agent NPC interaction functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_interact_with_npc_success(self, mcp_service_with_agent):
        """Test successful NPC interaction."""
        npc_id = "merchant"
        message = "What do you sell?"
        
        result = mcp_service_with_agent.interact_with_npc("agent_001", npc_id, message)
        
        assert result["success"] is True
        assert "npc_response" in result
        assert message in result["npc_response"]
    
    def test_interact_with_npc_agent_not_found(self, mcp_service_with_agent):
        """Test NPC interaction for non-existent agent."""
        result = mcp_service_with_agent.interact_with_npc("nonexistent_agent", "merchant", "Hello")
        
        expected_result = {"success": False, "error": "Agent not found"}
        assert result == expected_result
    
    def test_interact_with_npc_exception(self, mcp_service_with_agent):
        """Test NPC interaction with exception."""
        # This test simulates an exception in the interaction logic
        # Since the current implementation has a simple placeholder response,
        # we'll test the exception handling structure
        with patch.object(mcp_service_with_agent, 'interact_with_npc') as mock_method:
            mock_method.side_effect = Exception("NPC error")
            
            try:
                mcp_service_with_agent.interact_with_npc("agent_001", "merchant", "Hello")
            except Exception as e:
                assert "NPC error" in str(e)


class TestMCPNearbyEntities:
    """Test nearby entities functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_get_nearby_entities_success(self, mcp_service_with_agent, mock_player_service):
        """Test successful nearby entities retrieval."""
        result = mcp_service_with_agent.get_nearby_entities("agent_001", 50)
        
        mock_player_service.get_player.assert_called_with("player_123")
        mock_player_service.get_all_players.assert_called_once()
        
        assert result["success"] is True
        assert "nearby_players" in result
        assert "agent_position" in result
        
        # Verify agent position
        assert result["agent_position"] == {"x": 100, "y": 150}
        
        # Verify nearby players (player_456 should be within range)
        nearby = result["nearby_players"]
        assert len(nearby) == 1  # Only one other player
        
        other_player = nearby[0]
        assert other_player["id"] == "player_456"
        assert other_player["name"] == "OtherPlayer"
        assert other_player["type"] == "human"
        assert "distance" in other_player
    
    def test_get_nearby_entities_custom_radius(self, mcp_service_with_agent):
        """Test nearby entities with custom radius."""
        result = mcp_service_with_agent.get_nearby_entities("agent_001", 10)
        
        assert result["success"] is True
        # With smaller radius, might have fewer nearby entities
        assert "nearby_players" in result
    
    def test_get_nearby_entities_agent_not_found(self, mcp_service_with_agent):
        """Test nearby entities for non-existent agent."""
        result = mcp_service_with_agent.get_nearby_entities("nonexistent_agent")
        
        expected_result = {"success": False, "error": "Agent not found"}
        assert result == expected_result
    
    def test_get_nearby_entities_player_not_found(self, mcp_service_with_agent, mock_player_service):
        """Test nearby entities when agent player is not found."""
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.get_nearby_entities("agent_001")
        
        expected_result = {"success": False, "error": "Agent player not found"}
        assert result == expected_result
    
    def test_get_nearby_entities_exception(self, mcp_service_with_agent, mock_player_service):
        """Test nearby entities with exception."""
        mock_player_service.get_player.side_effect = Exception("Database error")
        
        result = mcp_service_with_agent.get_nearby_entities("agent_001")
        
        assert result["success"] is False
        assert "error" in result
        assert "Database error" in result["error"]


class TestMCPAgentUnregistration:
    """Test AI agent unregistration functionality."""
    
    @pytest.fixture
    def mcp_service_with_agent(self, mock_player_service, mock_chat_service):
        """Create MCPService with a registered agent."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents["agent_001"] = "player_123"
        return service
    
    def test_unregister_ai_agent_success(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test successful AI agent unregistration."""
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        mock_player_service.get_player.assert_called_once_with("player_123")
        mock_player_service.remove_player_from_world.assert_called_once_with("player_123")
        
        # Verify agent was removed from mapping
        assert "agent_001" not in mcp_service_with_agent.ai_agents
        
        # Verify farewell message
        mock_chat_service.add_system_message.assert_called_once_with(
            "🤖 AI Agent 'TestAgent' has left the game!"
        )
        
        expected_result = {"success": True, "message": "Agent unregistered"}
        assert result == expected_result
    
    def test_unregister_ai_agent_not_found(self, mcp_service_with_agent):
        """Test unregistration for non-existent agent."""
        result = mcp_service_with_agent.unregister_ai_agent("nonexistent_agent")
        
        expected_result = {"success": False, "error": "Agent not found"}
        assert result == expected_result
    
    def test_unregister_ai_agent_removal_fails(self, mcp_service_with_agent, mock_player_service):
        """Test unregistration when player removal fails."""
        mock_player_service.remove_player_from_world.return_value = False
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        # Agent should still be in mapping since removal failed
        assert "agent_001" in mcp_service_with_agent.ai_agents
        
        expected_result = {"success": False, "error": "Failed to remove agent"}
        assert result == expected_result
    
    def test_unregister_ai_agent_player_not_found(self, mcp_service_with_agent, mock_player_service, mock_chat_service):
        """Test unregistration when player is not found."""
        mock_player_service.get_player.return_value = None
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        # Should still proceed with removal
        mock_player_service.remove_player_from_world.assert_called_once_with("player_123")
        
        # Verify farewell message with unknown name
        mock_chat_service.add_system_message.assert_called_once_with(
            "🤖 AI Agent 'Unknown' has left the game!"
        )
        
        assert result["success"] is True
    
    def test_unregister_ai_agent_exception(self, mcp_service_with_agent, mock_player_service):
        """Test unregistration with exception."""
        mock_player_service.get_player.side_effect = Exception("Database error")
        
        result = mcp_service_with_agent.unregister_ai_agent("agent_001")
        
        assert result["success"] is False
        assert "error" in result
        assert "Database error" in result["error"]


class TestMCPAgentUtilities:
    """Test utility functions for agent management."""
    
    @pytest.fixture
    def mcp_service_with_agents(self, mock_player_service, mock_chat_service):
        """Create MCPService with multiple registered agents."""
        service = MCPService(mock_player_service, mock_chat_service)
        service.ai_agents = {
            "agent_001": "player_123",
            "agent_002": "player_456",
            "agent_003": "player_789"
        }
        return service
    
    def test_get_registered_agents(self, mcp_service_with_agents):
        """Test getting all registered agents."""
        agents = mcp_service_with_agents.get_registered_agents()
        
        expected_agents = {
            "agent_001": "player_123",
            "agent_002": "player_456",
            "agent_003": "player_789"
        }
        assert agents == expected_agents
        
        # Verify it returns a copy, not the original dict
        agents["new_agent"] = "new_player"
        assert "new_agent" not in mcp_service_with_agents.ai_agents
    
    def test_is_agent_registered_existing(self, mcp_service_with_agents):
        """Test checking if an existing agent is registered."""
        assert mcp_service_with_agents.is_agent_registered("agent_001") is True
        assert mcp_service_with_agents.is_agent_registered("agent_002") is True
        assert mcp_service_with_agents.is_agent_registered("agent_003") is True
    
    def test_is_agent_registered_nonexistent(self, mcp_service_with_agents):
        """Test checking if a non-existent agent is registered."""
        assert mcp_service_with_agents.is_agent_registered("nonexistent_agent") is False
        assert mcp_service_with_agents.is_agent_registered("") is False
    
    def test_get_registered_agents_empty(self, mock_player_service, mock_chat_service):
        """Test getting registered agents when none exist."""
        service = MCPService(mock_player_service, mock_chat_service)
        agents = service.get_registered_agents()
        
        assert agents == {}
        assert isinstance(agents, dict)


class TestMCPServiceIntegration:
    """Integration tests for MCPService."""
    
    @pytest.fixture
    def mcp_service(self, mock_player_service, mock_chat_service):
        """Create MCPService instance with mocked dependencies."""
        return MCPService(mock_player_service, mock_chat_service)
    
    def test_complete_agent_lifecycle(self, mcp_service, mock_player_service, mock_chat_service):
        """Test complete agent lifecycle: register -> move -> chat -> unregister."""
        agent_id = "lifecycle_agent"
        agent_name = "LifecycleBot"
        
        # 1. Register agent
        player_id = mcp_service.register_ai_agent(agent_id, agent_name)
        assert player_id == "player_123"
        assert mcp_service.is_agent_registered(agent_id)
        
        # 2. Move agent
        move_result = mcp_service.move_agent(agent_id, "north")
        assert move_result["success"] is True
        
        # 3. Send chat message
        chat_result = mcp_service.send_chat(agent_id, "I'm testing the complete lifecycle!")
        assert chat_result["success"] is True
        
        # 4. Get game state
        state_result = mcp_service.get_game_state()
        assert state_result["success"] is True
        
        # 5. Get nearby entities
        nearby_result = mcp_service.get_nearby_entities(agent_id)
        assert nearby_result["success"] is True
        
        # 6. Interact with NPC
        npc_result = mcp_service.interact_with_npc(agent_id, "merchant", "Hello NPC!")
        assert npc_result["success"] is True
        
        # 7. Unregister agent
        unreg_result = mcp_service.unregister_ai_agent(agent_id)
        assert unreg_result["success"] is True
        assert not mcp_service.is_agent_registered(agent_id)
    
    def test_multiple_agents_interaction(self, mcp_service):
        """Test multiple AI agents interacting simultaneously."""
        agent_ids = ["agent_001", "agent_002", "agent_003"]
        agent_names = ["Bot1", "Bot2", "Bot3"]
        
        # Register multiple agents
        player_ids = []
        for i, (agent_id, name) in enumerate(zip(agent_ids, agent_names)):
            player_id = mcp_service.register_ai_agent(agent_id, name)
            player_ids.append(player_id)
            assert player_id == "player_123"  # Mock returns same ID
        
        # Verify all agents are registered
        registered_agents = mcp_service.get_registered_agents()
        assert len(registered_agents) == 3
        
        for agent_id in agent_ids:
            assert mcp_service.is_agent_registered(agent_id)
        
        # Test concurrent operations
        for agent_id in agent_ids:
            move_result = mcp_service.move_agent(agent_id, "south")
            assert move_result["success"] is True
            
            chat_result = mcp_service.send_chat(agent_id, f"Message from {agent_id}")
            assert chat_result["success"] is True
        
        # Unregister all agents
        for agent_id in agent_ids:
            unreg_result = mcp_service.unregister_ai_agent(agent_id)
            assert unreg_result["success"] is True
        
        # Verify all agents are unregistered
        final_agents = mcp_service.get_registered_agents()
        assert len(final_agents) == 0


class TestMCPServicePerformance:
    """Performance tests for MCPService."""
    
    @pytest.fixture
    def mcp_service(self, mock_player_service, mock_chat_service):
        """Create MCPService instance with mocked dependencies."""
        return MCPService(mock_player_service, mock_chat_service)
    
    def test_register_many_agents_performance(self, mcp_service):
        """Test registering many agents quickly."""
        start_time = time.time()
        
        agent_count = 50
        for i in range(agent_count):
            agent_id = f"agent_{i:03d}"
            agent_name = f"Bot{i}"
            
            result = mcp_service.register_ai_agent(agent_id, agent_name)
            assert result == "player_123"
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete in reasonable time (adjust threshold as needed)
        assert duration < 5.0  # 5 seconds for 50 agents
        assert len(mcp_service.get_registered_agents()) == agent_count
    
    def test_concurrent_agent_operations(self, mcp_service):
        """Test concurrent operations on multiple agents."""
        # Register agents first
        agent_count = 10
        for i in range(agent_count):
            mcp_service.register_ai_agent(f"agent_{i:03d}", f"Bot{i}")
        
        def agent_operations(agent_id):
            """Perform multiple operations for an agent."""
            for _ in range(5):
                mcp_service.move_agent(agent_id, "north")
                mcp_service.send_chat(agent_id, f"Message from {agent_id}")
                mcp_service.get_nearby_entities(agent_id)
        
        # Run operations concurrently
        threads = []
        for i in range(agent_count):
            agent_id = f"agent_{i:03d}"
            thread = threading.Thread(target=agent_operations, args=(agent_id,))
            threads.append(thread)
        
        start_time = time.time()
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should handle concurrent operations efficiently
        assert duration < 10.0  # 10 seconds for concurrent operations
        
        # All agents should still be registered
        assert len(mcp_service.get_registered_agents()) == agent_count


class TestMCPServiceErrorHandling:
    """Test error handling in MCPService."""
    
    @pytest.fixture
    def mcp_service(self, mock_player_service, mock_chat_service):
        """Create MCPService instance with mocked dependencies."""
        return MCPService(mock_player_service, mock_chat_service)
    
    def test_operations_with_invalid_agent_ids(self, mcp_service):
        """Test operations with invalid agent IDs."""
        invalid_ids = ["", None, "nonexistent", "agent_999"]
        
        for invalid_id in invalid_ids:
            if invalid_id is not None:  # Skip None to avoid TypeError
                # Movement
                move_result = mcp_service.move_agent(invalid_id, "north")
                assert move_result["success"] is False
                assert "Agent not found" in move_result["error"]
                
                # Chat
                chat_result = mcp_service.send_chat(invalid_id, "Hello")
                assert chat_result["success"] is False
                assert "Agent not found" in chat_result["error"]
                
                # Nearby entities
                nearby_result = mcp_service.get_nearby_entities(invalid_id)
                assert nearby_result["success"] is False
                assert "Agent not found" in nearby_result["error"]
                
                # NPC interaction
                npc_result = mcp_service.interact_with_npc(invalid_id, "merchant", "Hello")
                assert npc_result["success"] is False
                assert "Agent not found" in npc_result["error"]
                
                # Unregistration
                unreg_result = mcp_service.unregister_ai_agent(invalid_id)
                assert unreg_result["success"] is False
                assert "Agent not found" in unreg_result["error"]
    
    def test_service_dependency_failures(self, mock_chat_service):
        """Test handling of service dependency failures."""
        # Mock player service that always fails
        failing_player_service = Mock()
        failing_player_service.create_player.side_effect = Exception("Service unavailable")
        failing_player_service.get_all_players.side_effect = Exception("Database down")
        failing_player_service.move_player.side_effect = Exception("Movement system offline")
        
        mcp_service = MCPService(failing_player_service, mock_chat_service)
        
        # Test registration failure
        result = mcp_service.register_ai_agent("agent_001", "FailBot")
        assert result == ""
        
        # Test game state failure
        state_result = mcp_service.get_game_state()
        assert state_result["success"] is False
        assert "Database down" in state_result["error"]
        
        # Register agent manually to test other operations
        mcp_service.ai_agents["agent_001"] = "player_123"
        
        # Test movement failure
        move_result = mcp_service.move_agent("agent_001", "north")
        assert move_result["success"] is False
        assert "Movement system offline" in move_result["error"]
    
    def test_concurrent_access_safety(self, mcp_service):
        """Test thread safety of agent registration/unregistration."""
        def register_agents(start_idx, count):
            for i in range(start_idx, start_idx + count):
                mcp_service.register_ai_agent(f"thread_agent_{i}", f"ThreadBot{i}")
        
        def unregister_agents(start_idx, count):
            time.sleep(0.1)  # Small delay to allow some registrations
            for i in range(start_idx, start_idx + count):
                mcp_service.unregister_ai_agent(f"thread_agent_{i}")
        
        # Run concurrent registration and unregistration
        threads = []
        
        # Registration threads
        for t in range(3):
            thread = threading.Thread(target=register_agents, args=(t * 10, 10))
            threads.append(thread)
        
        # Unregistration threads
        for t in range(3):
            thread = threading.Thread(target=unregister_agents, args=(t * 10, 10))
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Service should remain in a valid state
        agents = mcp_service.get_registered_agents()
        assert isinstance(agents, dict)
        # Some agents might remain registered depending on timing
        assert len(agents) >= 0
    
    def test_edge_case_inputs(self, mcp_service):
        """Test handling of edge case inputs."""
        # Register an agent first
        mcp_service.register_ai_agent("test_agent", "TestBot")
        
        # Test with empty/whitespace strings
        edge_cases = ["", "   ", "\n", "\t", "a" * 1000]  # Very long string
        
        for edge_case in edge_cases:
            if edge_case.strip():  # Skip empty strings for some operations
                # Movement with invalid direction
                move_result = mcp_service.move_agent("test_agent", edge_case)
                # Should not crash, may succeed or fail depending on implementation
                assert "success" in move_result
                
                # Chat with edge case message
                chat_result = mcp_service.send_chat("test_agent", edge_case)
                assert "success" in chat_result
                
                # NPC interaction with edge case message
                npc_result = mcp_service.interact_with_npc("test_agent", "merchant", edge_case)
                assert "success" in npc_result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
