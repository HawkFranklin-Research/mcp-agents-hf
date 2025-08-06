#!/usr/bin/env python3
"""
End-to-End Tests for Complete Gameplay Flow

Tests complete user workflows from start to finish.
"""

import pytest
import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.facades.game_facade import GameFacade


@pytest.mark.e2e
@pytest.mark.timeout(30)  # Add timeout for E2E tests
class TestGameplayFlow:
    """Test complete gameplay scenarios."""
    
    def test_complete_single_player_workflow(self):
        """Test complete single player workflow."""
        facade = GameFacade()
        
        # Step 1: Join game
        player_id = facade.join_game("E2ETestPlayer")
        assert player_id is not None
        
        try:
            # Step 2: Check initial stats
            stats = facade.get_player_stats(player_id)
            assert stats is not None
            assert 'level' in stats
            assert 'x' in stats
            assert 'y' in stats
            initial_x, initial_y = stats['x'], stats['y']
              # Step 3: Move around the world
            # Try different directions, some may be blocked by trees
            movements = [
                ("left", -30, 0),   # Move left (should work from starting position)
                ("down", 0, 30),    # Move down
                ("right", 30, 0),   # Move right
                ("up", 0, -30)      # Move up
            ]
            
            current_x, current_y = initial_x, initial_y
            successful_moves = 0
            
            for direction, dx, dy in movements:
                success, position, events = facade.move_player(player_id, direction)
                
                if success:
                    successful_moves += 1
                    assert isinstance(position, dict)
                    assert 'x' in position and 'y' in position
                    
                    # Update current position for next move
                    current_x, current_y = position['x'], position['y']
                    print(f"Successfully moved {direction} to ({current_x}, {current_y})")
                else:
                    print(f"Movement {direction} blocked (likely by tree)")
            
            # Ensure at least one movement was successful
            assert successful_moves > 0, "At least one movement should succeed"
              # Step 4: Send public chat message
            message_result = facade.send_chat_message(player_id, "Hello from E2E test!")
            assert message_result is not None            # Step 5: Get recent messages to verify our message
            recent_messages = facade.get_recent_chat_messages()
            assert isinstance(recent_messages, list)
            assert any(msg.get('message') == "Hello from E2E test!" for msg in recent_messages)
            
            # Step 6: Check final game state
            final_state = facade.get_game_state()
            assert isinstance(final_state, dict)
            assert 'players' in final_state
            assert player_id in final_state['players']
            
        finally:
            # Step 7: Leave game
            facade.leave_game(player_id)
            
            # Verify player is removed
            final_state = facade.get_game_state()
            assert player_id not in final_state['players']
    
    def test_multi_player_interaction_workflow(self):
        """Test multi-player interaction workflow."""
        facade = GameFacade()
        
        # Create multiple players
        player1_id = facade.join_game("E2EPlayer1")
        player2_id = facade.join_game("E2EPlayer2")
        
        try:
            # Verify both players exist
            game_state = facade.get_game_state()
            assert player1_id in game_state['players']
            assert player2_id in game_state['players']
            
            # Move players near each other
            facade.move_player(player1_id, "right")
            facade.move_player(player1_id, "right")
            facade.move_player(player2_id, "right")
            facade.move_player(player2_id, "down")
            
            # Test proximity detection
            proximity1 = facade.get_proximity_info(player1_id)
            proximity2 = facade.get_proximity_info(player2_id)
            
            assert isinstance(proximity1, dict)
            assert isinstance(proximity2, dict)
            assert 'nearby_entities' in proximity1
            assert 'nearby_entities' in proximity2
            
            # Test private messaging (if players are nearby)
            nearby_entities1 = proximity1.get('nearby_entities', [])
            if any(entity.get('id') == player2_id for entity in nearby_entities1):
                # Players are nearby, test private messaging
                private_msg_result = facade.send_private_message(player1_id, player2_id, "Private hello!")
                assert private_msg_result is not None
                
                # Get private messages
                private_messages = facade.get_private_messages(player1_id, player2_id)
                assert isinstance(private_messages, list)
                assert any(msg.get('content') == "Private hello!" for msg in private_messages)
            
            # Test public chat from both players
            facade.send_public_message(player1_id, "Player 1 says hello!")
            facade.send_public_message(player2_id, "Player 2 says hello!")
            
            # Verify both messages appear in recent messages
            recent_messages = facade.get_recent_messages()
            assert any(msg.get('content') == "Player 1 says hello!" for msg in recent_messages)
            assert any(msg.get('content') == "Player 2 says hello!" for msg in recent_messages)
            
        finally:
            facade.leave_game(player1_id)
            facade.leave_game(player2_id)
    
    def test_npc_interaction_workflow(self):
        """Test NPC interaction workflow."""
        facade = GameFacade()
        
        player_id = facade.join_game("NPCTestPlayer")
        
        try:
            # Get all NPCs
            game_state = facade.get_game_state()
            npcs = game_state.get('npcs', {})
            assert len(npcs) > 0, "Should have NPCs in the game"
            
            # Find Donald NPC
            donald_npc = None
            for npc in npcs.values():
                if npc.get('id') == 'donald' or npc.get('name') == 'Donald the Trader':
                    donald_npc = npc
                    break
            
            assert donald_npc is not None, "Donald NPC should exist"
            assert donald_npc['char'] == '💼'
            
            # Move player near Donald (assuming Donald is at a known position)
            donald_x, donald_y = donald_npc['x'], donald_npc['y']
            
            # Get player position
            player_stats = facade.get_player_stats(player_id)
            player_x, player_y = player_stats['x'], player_stats['y']
            
            # Move towards Donald (simplified movement)
            if player_x < donald_x:
                facade.move_player(player_id, "right")
            elif player_x > donald_x:
                facade.move_player(player_id, "left")
                
            if player_y < donald_y:
                facade.move_player(player_id, "down")
            elif player_y > donald_y:
                facade.move_player(player_id, "up")
            
            # Check proximity to NPCs
            proximity = facade.get_proximity_info(player_id)
            nearby_entities = proximity.get('nearby_entities', [])
            
            # Verify we can see nearby entities (including NPCs)
            assert isinstance(nearby_entities, list)
            
        finally:
            facade.leave_game(player_id)
    
    def test_keyboard_controls_e2e(self):
        """Test keyboard controls end-to-end."""
        facade = GameFacade()
        
        player_id = facade.join_game("KeyboardE2EPlayer")
        
        try:
            # Test all keyboard movement directions
            keyboard_movements = {
                "W": "north",
                "A": "west", 
                "S": "south",
                "D": "east",
                "ArrowUp": "north",
                "ArrowLeft": "west",
                "ArrowDown": "south",
                "ArrowRight": "east"
            }
            
            initial_stats = facade.get_player_stats(player_id)
            start_x, start_y = initial_stats['x'], initial_stats['y']
            
            for key, direction in keyboard_movements.items():
                # Test movement in each direction
                success, position, events = facade.move_player(player_id, direction)
                assert success, f"Keyboard movement {key} -> {direction} should succeed"
                assert isinstance(position, dict)
                assert 'x' in position and 'y' in position
                
                # Verify position changed
                assert position['x'] != start_x or position['y'] != start_y, f"Position should change for {direction}"
                
                # Move back to start position for next test
                facade.move_player(player_id, "north")  # Reset position
            
        finally:
            facade.leave_game(player_id)
    
    def test_plugin_system_e2e(self):
        """Test plugin system end-to-end."""
        facade = GameFacade()
        
        # Check if plugins are loaded
        game_state = facade.get_game_state()
        assert 'plugins' in game_state or hasattr(facade, 'get_loaded_plugins')
        
        # Test that trading plugin exists (if implemented)
        plugins_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'plugins'
        )
        trading_plugin_path = os.path.join(plugins_dir, 'trading_system_plugin.py')
        
        if os.path.exists(trading_plugin_path):
            # Plugin file exists, test basic functionality
            player_id = facade.join_game("PluginTestPlayer")
            
            try:
                # Test that game works with plugins present
                success, position, events = facade.move_player(player_id, "right")
                assert success, "Game should work with plugins loaded"
                
                # Test public messaging (may be enhanced by plugins)
                msg_result = facade.send_public_message(player_id, "Testing with plugins!")
                assert msg_result is not None
                
            finally:
                facade.leave_game(player_id)
