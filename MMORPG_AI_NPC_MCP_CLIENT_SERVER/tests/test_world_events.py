#!/usr/bin/env python3
"""Test script to check world events functionality."""

from src.facades.game_facade import GameFacade

def test_world_events():
    """Test world events functionality."""
    print("Testing world events functionality...")
    
    try:
        facade = GameFacade()
        
        # Check current events
        events = facade.get_world_events()
        print(f"Current world events: {len(events)}")
        
        if events:
            print("\nRecent events:")
            for i, event in enumerate(events[-5:], 1):
                timestamp = event.get('timestamp', 'N/A')
                event_text = event.get('event', 'N/A')
                print(f"  {i}. [{timestamp}] {event_text}")
        else:
            print("No world events found.")
        
        # Add a test event
        print("\nAdding test world event...")
        test_player_id = facade.join_game("TestPlayer")
        
        if test_player_id:
            print(f"Test player joined with ID: {test_player_id}")
            
            # Try to move the player to generate events
            success, position, move_events = facade.move_player(test_player_id, "right")
            if success:
                print(f"Player moved to: {position}")
                if move_events:
                    print(f"Move events: {move_events}")
            
            # Check events again
            events_after = facade.get_world_events()
            print(f"\nWorld events after test: {len(events_after)}")
            
            if len(events_after) > len(events):
                print("New events:")
                for event in events_after[len(events):]:
                    timestamp = event.get('timestamp', 'N/A')
                    event_text = event.get('event', 'N/A')
                    print(f"  [{timestamp}] {event_text}")
            
            # Clean up
            facade.leave_game(test_player_id)
            print(f"Test player {test_player_id} left the game")
        
    except Exception as e:
        print(f"Error testing world events: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_world_events()
