"""
Comprehensive unit tests for NPCService.

This test suite covers:
- NPC behavior system (DonaldBehavior, GenericNPCBehavior)
- Movement system for roaming NPCs
- NPC response generation and personality handling
- Behavior management (add/remove behaviors)
- Position updates and world interaction
- Integration with game world
- Error handling and edge cases
"""

import pytest
import time
import threading
from unittest.mock import Mock, MagicMock, patch
from typing import Dict, Any

from src.services.npc_service import NPCService, DonaldBehavior, GenericNPCBehavior
from src.interfaces.npc_interfaces import INPCBehavior


def create_npc_data(name, personality, x, y, is_moving=False):
    """Helper function to create NPC data dict."""
    npc_data = {
        'name': name,
        'personality': personality,
        'x': x,
        'y': y,
    }
    if is_moving:
        npc_data['type'] = 'moving'
        npc_data['movement'] = {
            'direction_x': 1,
            'direction_y': 1,
            'speed': 1,
            'last_move': 0
        }
    return npc_data


class TestDonaldBehavior:
    """Test the DonaldBehavior class."""
    
    @pytest.fixture
    def donald_behavior(self):
        """Create DonaldBehavior instance."""
        return DonaldBehavior()
    
    def test_initialization(self, donald_behavior):
        """Test DonaldBehavior initialization."""
        assert isinstance(donald_behavior.responses, list)
        assert len(donald_behavior.responses) > 0
        assert isinstance(donald_behavior.greetings, list)
        assert len(donald_behavior.greetings) > 0
    
    def test_can_handle_donald(self, donald_behavior):
        """Test that DonaldBehavior only handles 'donald' NPC."""
        assert donald_behavior.can_handle("donald") is True
        assert donald_behavior.can_handle("merchant") is False
        assert donald_behavior.can_handle("scholar") is False
        assert donald_behavior.can_handle("") is False
    
    def test_get_greeting(self, donald_behavior):
        """Test greeting generation."""
        greeting = donald_behavior.get_greeting("donald")
        assert isinstance(greeting, str)
        assert len(greeting) > 0
        assert greeting in donald_behavior.greetings
    
    def test_get_greeting_with_player(self, donald_behavior):
        """Test greeting generation with player ID."""
        greeting = donald_behavior.get_greeting("donald", "player123")
        assert isinstance(greeting, str)
        assert len(greeting) > 0
    
    def test_trade_keywords_response(self, donald_behavior):
        """Test responses to trade-related keywords."""
        trade_keywords = ["buy", "sell", "trade", "shop", "item"]
        for keyword in trade_keywords:
            response = donald_behavior.get_response("donald", f"I want to {keyword}")
            assert isinstance(response, str)
            assert len(response) > 0
            # Should be trade-specific response
            assert any(word in response.lower() for word in ["deal", "trade", "inventory", "price"])
    
    def test_greeting_keywords_response(self, donald_behavior):
        """Test responses to greeting keywords."""
        greeting_keywords = ["hello", "hi", "hey", "greetings"]
        for keyword in greeting_keywords:
            response = donald_behavior.get_response("donald", keyword)
            assert isinstance(response, str)
            assert len(response) > 0
            assert response in donald_behavior.greetings
    
    def test_help_keywords_response(self, donald_behavior):
        """Test responses to help keywords."""
        help_keywords = ["help", "assist", "support"]
        for keyword in help_keywords:
            response = donald_behavior.get_response("donald", f"I need {keyword}")
            assert isinstance(response, str)
            assert len(response) > 0
            assert any(word in response.lower() for word in ["help", "helping", "helpful"])
    
    def test_special_keywords_response(self, donald_behavior):
        """Test responses to special keywords."""
        # Wall/build keywords
        response = donald_behavior.get_response("donald", "Tell me about the wall")
        assert "wall" in response.lower()
        
        # Fake news keywords
        response = donald_behavior.get_response("donald", "That's fake news")
        assert "fake news" in response.lower()
    
    def test_default_response(self, donald_behavior):
        """Test default response for unmatched messages."""
        response = donald_behavior.get_response("donald", "random message with no keywords")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_case_insensitive_keywords(self, donald_behavior):
        """Test that keyword matching is case insensitive."""
        response1 = donald_behavior.get_response("donald", "HELLO")
        response2 = donald_behavior.get_response("donald", "hello")
        response3 = donald_behavior.get_response("donald", "Hello")
        
        # All should return greeting responses
        assert response1 in donald_behavior.greetings
        assert response2 in donald_behavior.greetings
        assert response3 in donald_behavior.greetings


class TestGenericNPCBehavior:
    """Test the GenericNPCBehavior class."""
    
    @pytest.fixture
    def generic_behavior(self):
        """Create GenericNPCBehavior instance."""
        return GenericNPCBehavior()
    
    def test_initialization(self, generic_behavior):
        """Test GenericNPCBehavior initialization."""
        assert hasattr(generic_behavior, 'personality_responses')
        assert isinstance(generic_behavior.personality_responses, dict)
        assert len(generic_behavior.personality_responses) > 0
    
    def test_can_handle_known_personalities(self, generic_behavior):
        """Test that GenericNPCBehavior handles known personality types."""
        known_personalities = ["merchant", "scholar", "healer", "guard"]
        for personality in known_personalities:
            assert generic_behavior.can_handle(personality) is True
    
    def test_can_handle_unknown_personality(self, generic_behavior):
        """Test handling of unknown personality types."""
        assert generic_behavior.can_handle("unknown_personality") is True
        assert generic_behavior.can_handle("") is True
    
    def test_merchant_personality_response(self, generic_behavior):
        """Test merchant personality responses."""
        response = generic_behavior.get_response("merchant", "hello")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_scholar_personality_response(self, generic_behavior):
        """Test scholar personality responses."""
        response = generic_behavior.get_response("scholar", "hello")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_fallback_for_unknown_personality(self, generic_behavior):
        """Test fallback response for unknown personality."""
        response = generic_behavior.get_response("unknown_npc", "hello")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_get_greeting(self, generic_behavior):
        """Test greeting generation for different personalities."""
        personalities = ["merchant", "scholar", "healer", "guard"]
        for personality in personalities:
            greeting = generic_behavior.get_greeting(personality)
            assert isinstance(greeting, str)
            assert len(greeting) > 0


class TestNPCService:
    """Test the NPCService class."""
    
    @pytest.fixture
    def mock_game_world(self):
        """Create mock game world."""
        world = Mock()
        world.npcs = {}
        world.add_npc = Mock()
        world.get_npc = Mock()
        world.get_all_npcs = Mock(return_value={})
        world.get_all_players = Mock(return_value={})
        world.add_world_event = Mock()
        return world
    
    @pytest.fixture
    def npc_service(self, mock_game_world):
        """Create NPCService instance."""
        service = NPCService(mock_game_world)
        # Stop movement system for most tests
        service.stop_movement_system()
        return service
    
    def test_initialization(self, npc_service, mock_game_world):
        """Test NPCService initialization."""
        assert npc_service.game_world == mock_game_world
        assert isinstance(npc_service.behaviors, list)
        assert len(npc_service.behaviors) == 2
        
        # Check behavior types
        behavior_types = [type(b).__name__ for b in npc_service.behaviors]
        assert 'DonaldBehavior' in behavior_types
        assert 'GenericNPCBehavior' in behavior_types
    
    def test_get_npc_response_donald(self, npc_service):
        """Test getting response for Donald NPC."""
        response = npc_service.get_npc_response("donald", "hello", "player123")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_get_npc_response_generic(self, npc_service):
        """Test getting response for generic NPC."""
        response = npc_service.get_npc_response("merchant", "hello", "player123")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_get_npc_response_unknown(self, npc_service):
        """Test getting response for unknown NPC (uses generic behavior)."""
        response = npc_service.get_npc_response("unknown", "hello", "player123")
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_get_npc_response_error_handling(self, npc_service):
        """Test error handling in get_npc_response."""
        # Mock behavior to raise exception
        npc_service.behaviors[0].get_response = Mock(side_effect=Exception("Test error"))
        
        response = npc_service.get_npc_response("donald", "hello")
        assert response == "Sorry, I'm having trouble understanding you right now."
    
    def test_register_npc_with_add_npc_method(self, npc_service, mock_game_world):
        """Test registering NPC when game world has add_npc method."""
        npc_data = create_npc_data('Test NPC', 'merchant', 100, 200)
        
        result = npc_service.register_npc("test_npc", npc_data)
        
        assert result == True
        mock_game_world.add_npc.assert_called_once_with("test_npc", npc_data)
    
    def test_register_npc_direct_access(self, npc_service, mock_game_world):
        """Test registering NPC with direct npcs dict access."""
        del mock_game_world.add_npc  # Remove add_npc method
        
        npc_data = create_npc_data('Test NPC', 'merchant', 100, 200)
        
        result = npc_service.register_npc("test_npc", npc_data)
        
        assert result == True
        assert mock_game_world.npcs["test_npc"] == npc_data
    
    def test_register_npc_error_handling(self, npc_service, mock_game_world):
        """Test error handling in register_npc."""
        mock_game_world.add_npc.side_effect = Exception("Test error")
        
        result = npc_service.register_npc("test_npc", {})
        assert result == False
    
    def test_get_npc_with_method(self, npc_service, mock_game_world):
        """Test getting NPC when game world has get_npc method."""
        expected_npc = {'name': 'Test NPC', 'x': 100, 'y': 200}
        mock_game_world.get_npc.return_value = expected_npc
        
        result = npc_service.get_npc("test_npc")
        
        assert result == expected_npc
        mock_game_world.get_npc.assert_called_once_with("test_npc")
    
    def test_get_npc_direct_access(self, npc_service, mock_game_world):
        """Test getting NPC with direct npcs dict access."""
        del mock_game_world.get_npc  # Remove get_npc method
        
        expected_npc = {'name': 'Test NPC', 'x': 100, 'y': 200}
        mock_game_world.npcs["test_npc"] = expected_npc
        
        result = npc_service.get_npc("test_npc")
        assert result == expected_npc
    
    def test_get_npc_not_found(self, npc_service, mock_game_world):
        """Test getting non-existent NPC."""
        mock_game_world.get_npc.return_value = None
        
        result = npc_service.get_npc("nonexistent")
        assert result is None
    
    def test_update_npc_position_success(self, npc_service, mock_game_world):
        """Test successful NPC position update."""
        npc_data = {'name': 'Test NPC', 'x': 100, 'y': 200}
        mock_game_world.get_npc.return_value = npc_data
        
        result = npc_service.update_npc_position("test_npc", 150, 250)
        
        assert result == True
        assert npc_data['x'] == 150
        assert npc_data['y'] == 250
    
    def test_update_npc_position_not_found(self, npc_service, mock_game_world):
        """Test position update for non-existent NPC."""
        mock_game_world.get_npc.return_value = None
        
        result = npc_service.update_npc_position("nonexistent", 150, 250)
        assert result == False
    
    def test_get_npc_greeting_donald(self, npc_service):
        """Test getting greeting for Donald NPC."""
        greeting = npc_service.get_npc_greeting("donald", "player123")
        assert isinstance(greeting, str)
        assert len(greeting) > 0
    
    def test_get_npc_greeting_generic(self, npc_service):
        """Test getting greeting for generic NPC."""
        greeting = npc_service.get_npc_greeting("merchant", "player123")
        assert isinstance(greeting, str)
        assert len(greeting) > 0
    
    def test_add_behavior_success(self, npc_service):
        """Test successfully adding a new behavior."""
        class TestBehavior(INPCBehavior):
            def get_response(self, npc_id: str, message: str, player_id: str = None) -> str:
                return "Test response"
            
            def get_greeting(self, npc_id: str, player_id: str = None) -> str:
                return "Test greeting"
            
            def can_handle(self, npc_id: str) -> bool:
                return npc_id == "test"
        
        test_behavior = TestBehavior()
        original_count = len(npc_service.behaviors)
        
        result = npc_service.add_behavior(test_behavior)
        
        assert result == True
        assert len(npc_service.behaviors) == original_count + 1
        # Should be inserted before the last behavior (GenericNPCBehavior)
        assert npc_service.behaviors[-2] == test_behavior
    
    def test_remove_behavior_success(self, npc_service):
        """Test successfully removing a behavior."""
        original_count = len(npc_service.behaviors)
        
        result = npc_service.remove_behavior(DonaldBehavior)
        
        assert result == True
        assert len(npc_service.behaviors) == original_count - 1
        # Should not contain DonaldBehavior anymore
        behavior_types = [type(b) for b in npc_service.behaviors]
        assert DonaldBehavior not in behavior_types
    
    def test_get_all_npcs_with_method(self, npc_service, mock_game_world):
        """Test getting all NPCs when game world has get_all_npcs method."""
        expected_npcs = {
            'npc1': {'name': 'NPC 1'},
            'npc2': {'name': 'NPC 2'}
        }
        mock_game_world.get_all_npcs.return_value = expected_npcs
        
        result = npc_service.get_all_npcs()
        
        assert result == expected_npcs
    
    def test_get_all_npcs_direct_access(self, npc_service, mock_game_world):
        """Test getting all NPCs with direct npcs dict access."""
        del mock_game_world.get_all_npcs  # Remove get_all_npcs method
        
        expected_npcs = {
            'npc1': {'name': 'NPC 1'},
            'npc2': {'name': 'NPC 2'}
        }
        mock_game_world.npcs = expected_npcs
        
        result = npc_service.get_all_npcs()
        assert result == expected_npcs


class TestNPCMovement:
    """Test NPC movement system."""
    
    @pytest.fixture
    def mock_world(self):
        """Create mock world service."""
        world = Mock()
        world.npcs = {}
        world.get_npcs_at_position = Mock(return_value=[])
        world.get_players_at_position = Mock(return_value=[])
        world.update_npc_position = Mock()
        world.get_all_players = Mock(return_value={})
        world.add_world_event = Mock()
        world.world_width = 475
        world.world_height = 375
        return world
    
    @pytest.fixture
    def npc_service(self, mock_world):
        """Create NPCService instance."""
        service = NPCService(mock_world)
        service.stop_movement_system()  # Stop automatic movement for testing
        return service
    
    def test_update_moving_npcs_basic(self, npc_service, mock_world):
        """Test basic moving NPC update."""
        # Register a moving NPC
        npc_data = create_npc_data('Roaming Rick', 'merchant', 10, 10, is_moving=True)
        npc_service.register_npc('roaming_rick', npc_data)
        mock_world.npcs['roaming_rick'] = npc_data
        mock_world.get_all_npcs = Mock(return_value={'roaming_rick': npc_data})
        
        # Update moving NPCs
        npc_service.update_moving_npcs()
        
        # NPC should have moved
        npc = mock_world.npcs['roaming_rick']
        assert npc['x'] != 10 or npc['y'] != 10
    
    def test_update_moving_npcs_boundary_collision(self, npc_service, mock_world):
        """Test NPC movement with boundary collision."""
        # Place NPC at edge of world
        npc_data = create_npc_data('Edge NPC', 'merchant', 0, 0, is_moving=True)
        # Set last move time to past to force movement
        npc_data['movement']['last_move'] = time.time() - 10
        
        npc_service.register_npc('edge_npc', npc_data)
        mock_world.npcs['edge_npc'] = npc_data
        mock_world.get_all_npcs = Mock(return_value={'edge_npc': npc_data})
        
        # Update multiple times to test boundary handling
        for _ in range(5):
            npc_service.update_moving_npcs()
            npc = mock_world.npcs['edge_npc']
            # Should stay within bounds
            assert 0 <= npc['x'] <= mock_world.world_width
            assert 0 <= npc['y'] <= mock_world.world_height
    
    def test_update_moving_npcs_timing(self, npc_service, mock_world):
        """Test movement timing (shouldn't move too frequently)."""
        npc_data = create_npc_data('Timer NPC', 'merchant', 10, 10, is_moving=True)
        # Set recent move time
        npc_data['movement']['last_move'] = time.time()
        
        npc_service.register_npc('timer_npc', npc_data)
        mock_world.npcs['timer_npc'] = npc_data
        mock_world.get_all_npcs = Mock(return_value={'timer_npc': npc_data})
        
        original_x, original_y = npc_data['x'], npc_data['y']
        
        # Update - should not move due to timing
        npc_service.update_moving_npcs()
        
        npc = mock_world.npcs['timer_npc']
        # Should not have moved
        assert npc['x'] == original_x
        assert npc['y'] == original_y
    
    def test_update_moving_npcs_world_events(self, npc_service, mock_world):
        """Test that world events are added when NPCs move."""
        npc_data = create_npc_data('Event NPC', 'merchant', 10, 10, is_moving=True)
        npc_data['movement']['last_move'] = time.time() - 10  # Force movement
        
        npc_service.register_npc('event_npc', npc_data)
        mock_world.npcs['event_npc'] = npc_data
        mock_world.get_all_npcs = Mock(return_value={'event_npc': npc_data})
        
        npc_service.update_moving_npcs()
        
        # Should have added world event
        mock_world.add_world_event.assert_called()
    
    def test_update_moving_npcs_error_handling(self, npc_service, mock_world):
        """Test error handling in update_moving_npcs."""
        # Make get_all_npcs raise an error
        mock_world.get_all_npcs = Mock(side_effect=Exception("Test error"))
        
        # Should not raise exception
        try:
            npc_service.update_moving_npcs()
        except Exception:
            pytest.fail("update_moving_npcs should handle errors gracefully")


class TestNPCServiceIntegration:
    """Integration tests for NPCService."""
    
    @pytest.fixture
    def mock_world(self):
        """Create mock world service."""
        world = Mock()
        world.npcs = {}
        world.get_npcs_at_position = Mock(return_value=[])
        world.get_players_at_position = Mock(return_value=[])
        world.update_npc_position = Mock()
        world.get_all_players = Mock(return_value={})
        world.add_world_event = Mock()
        return world
    
    @pytest.fixture
    def npc_service(self, mock_world):
        """Create NPCService instance."""
        service = NPCService(mock_world)
        service.stop_movement_system()
        return service
    
    def test_complete_npc_conversation_flow(self, npc_service):
        """Test complete conversation flow with NPC."""
        # Register Donald NPC
        npc_data = create_npc_data('Donald Trump', 'donald', 10, 20)
        npc_service.register_npc('donald', npc_data)
        
        # Get greeting
        greeting = npc_service.get_npc_greeting('donald', 'player123')
        assert isinstance(greeting, str)
        assert len(greeting) > 0
        
        # Have conversation
        response1 = npc_service.get_npc_response('donald', 'hello')
        assert isinstance(response1, str)
        
        response2 = npc_service.get_npc_response('donald', 'tell me about trade')
        assert isinstance(response2, str)
        assert any(word in response2.lower() for word in ["deal", "trade", "inventory"])
    
    def test_multiple_npc_behavior_priority(self, npc_service):
        """Test behavior priority with multiple NPCs."""
        # Register different NPCs
        npc_service.register_npc('donald', create_npc_data('Donald Trump', 'donald', 10, 20))
        npc_service.register_npc('merchant', create_npc_data('Shop Keeper', 'merchant', 15, 25))
        
        # Donald should use DonaldBehavior
        donald_response = npc_service.get_npc_response('donald', 'hello')
        assert isinstance(donald_response, str)
        
        # Merchant should use GenericNPCBehavior
        merchant_response = npc_service.get_npc_response('merchant', 'hello')
        assert isinstance(merchant_response, str)
        
        # Responses should be different due to different behaviors
        assert donald_response != merchant_response
    
    def test_custom_behavior_integration(self, npc_service):
        """Test integration of custom behavior."""
        # Create custom behavior
        class TestBehavior(INPCBehavior):
            def can_handle(self, npc_id: str) -> bool:
                return npc_id == "test_npc"
            
            def get_response(self, npc_id: str, message: str, player_id: str = None) -> str:
                return f"Test response to: {message}"
            
            def get_greeting(self, npc_id: str, player_id: str = None) -> str:
                return "Test greeting"
        
        # Add custom behavior
        test_behavior = TestBehavior()
        npc_service.add_behavior(test_behavior)
        
        # Register NPC that uses custom behavior
        npc_service.register_npc('test_npc', create_npc_data('Test NPC', 'custom', 10, 20))
        
        # Test custom behavior
        response = npc_service.get_npc_response('test_npc', 'hello world')
        assert response == "Test response to: hello world"
        
        greeting = npc_service.get_npc_greeting('test_npc')
        assert greeting == "Test greeting"
    
    def test_concurrent_npc_operations(self, npc_service):
        """Test concurrent NPC operations."""
        # Register multiple NPCs
        for i in range(5):
            npc_data = create_npc_data(f'NPC {i}', 'merchant', i*5, i*5, is_moving=True)
            npc_service.register_npc(f'npc_{i}', npc_data)
        
        def update_npcs():
            for i in range(5):
                npc_service.update_npc_position(f'npc_{i}', i*10, i*10)
        
        def get_responses():
            responses = []
            for i in range(5):
                response = npc_service.get_npc_response(f'npc_{i}', 'hello')
                responses.append(response)
            return responses
        
        # Run operations concurrently
        threads = []
        threads.append(threading.Thread(target=update_npcs))
        threads.append(threading.Thread(target=get_responses))
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Verify all NPCs still exist and are functional
        for i in range(5):
            response = npc_service.get_npc_response(f'npc_{i}', 'test')
            assert isinstance(response, str)


class TestNPCServiceErrorHandling:
    """Test error handling in NPCService."""
    
    @pytest.fixture
    def mock_world_with_errors(self):
        """Create mock world service that raises errors."""
        world = Mock()
        world.npcs = {}
        world.update_npc_position = Mock(side_effect=Exception("World update error"))
        world.get_npcs_at_position = Mock(side_effect=Exception("World query error"))
        world.get_players_at_position = Mock(side_effect=Exception("Player query error"))
        world.get_all_npcs = Mock(return_value={})
        return world
    
    @pytest.fixture
    def npc_service_with_errors(self, mock_world_with_errors):
        """Create NPCService with error-prone world."""
        service = NPCService(mock_world_with_errors)
        service.stop_movement_system()
        return service
    
    def test_world_update_error_handling(self, npc_service_with_errors, mock_world_with_errors):
        """Test handling of world update errors."""
        npc_data = create_npc_data('Error NPC', 'merchant', 10, 10)
        npc_service_with_errors.register_npc('error_npc', npc_data)
        mock_world_with_errors.npcs['error_npc'] = npc_data
        mock_world_with_errors.get_npc = Mock(return_value=npc_data)
        
        # Should not raise exception despite world error
        try:
            result = npc_service_with_errors.update_npc_position('error_npc', 20, 30)
            # NPC position should still be updated locally
            assert npc_data['x'] == 20
            assert npc_data['y'] == 30
        except Exception:
            pytest.fail("Should handle world update errors gracefully")
    
    def test_behavior_error_handling(self, npc_service_with_errors):
        """Test handling of behavior errors."""
        # Create behavior that raises errors
        class ErrorBehavior(INPCBehavior):
            def can_handle(self, npc_id: str) -> bool:
                return npc_id == "error_npc"
            
            def get_response(self, npc_id: str, message: str, player_id: str = None) -> str:
                raise Exception("Behavior error")
            
            def get_greeting(self, npc_id: str, player_id: str = None) -> str:
                raise Exception("Greeting error")
        
        error_behavior = ErrorBehavior()
        npc_service_with_errors.add_behavior(error_behavior)
        
        npc_service_with_errors.register_npc('error_npc', create_npc_data('Error NPC', 'error', 10, 20))
          # Should handle behavior errors gracefully
        response = npc_service_with_errors.get_npc_response('error_npc', 'hello')
        # Should fall back to error handling response
        assert response == "Sorry, I'm having trouble understanding you right now."
        
        # get_npc_greeting doesn't have error handling, so it will raise exception
        with pytest.raises(Exception):
            npc_service_with_errors.get_npc_greeting('error_npc')
    
    def test_concurrent_access_error_handling(self, npc_service_with_errors, mock_world_with_errors):
        """Test handling of concurrent access errors."""
        npc_data = create_npc_data('Concurrent NPC', 'merchant', 10, 10)
        npc_service_with_errors.register_npc('concurrent_npc', npc_data)
        mock_world_with_errors.npcs['concurrent_npc'] = npc_data
        mock_world_with_errors.get_npc = Mock(return_value=npc_data)
        
        def modify_npc():
            try:
                for i in range(10):
                    npc_service_with_errors.update_npc_position('concurrent_npc', i, i)
                    time.sleep(0.01)
            except Exception:
                pass  # Expected in concurrent scenarios
        
        def read_npc():
            try:
                for i in range(10):
                    npc_service_with_errors.get_npc('concurrent_npc')
                    npc_service_with_errors.get_npc_response('concurrent_npc', 'hello')
                    time.sleep(0.01)
            except Exception:
                pass  # Expected in concurrent scenarios
        
        # Run concurrent operations
        threads = [
            threading.Thread(target=modify_npc),
            threading.Thread(target=read_npc),
            threading.Thread(target=modify_npc)
        ]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # NPC should still exist and be accessible
        npc = mock_world_with_errors.npcs.get('concurrent_npc')
        assert npc is not None
    
    def test_empty_message_handling(self, npc_service_with_errors):
        """Test handling of empty or invalid messages."""
        npc_service_with_errors.register_npc('message_npc', create_npc_data('Message NPC', 'merchant', 10, 20))
        
        # Test empty message
        response = npc_service_with_errors.get_npc_response('message_npc', '')
        assert isinstance(response, str)
        
        # Test None message
        response = npc_service_with_errors.get_npc_response('message_npc', None)
        assert isinstance(response, str)
        
        # Test very long message
        long_message = 'a' * 10000
        response = npc_service_with_errors.get_npc_response('message_npc', long_message)
        assert isinstance(response, str)
