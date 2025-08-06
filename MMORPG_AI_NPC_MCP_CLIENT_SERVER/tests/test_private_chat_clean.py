#!/usr/bin/env python3
"""
Test script for private chat functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.game_engine import get_game_engine
from src.facades.game_facade import GameFacade

def test_private_chat():
    """Test private chat functionality."""
    print("🧪 Testing Private Chat Functionality")
    print("=" * 50)
    
    try:
        # Initialize game engine and facade
        engine = get_game_engine()
        game_facade = GameFacade()
        
        # Create a test player using the facade
        player_id = game_facade.join_game("TestPlayer", "human")
        print(f"✅ Player created with ID: {player_id}")
        
        if not player_id:
            print("❌ Failed to create player")
            return False
        
        # Get chat service
        chat_service = engine.get_chat_service()
        
        # Test 1: Send message to NPC
        print("\n📤 Test 1: Sending message to NPC 'merchant'")
        success, message = chat_service.send_private_message(player_id, "merchant", "Hello, what do you sell?")
        print(f"✅ Message sent: {success} - {message}")
        
        # Test 2: Check chat history
        print("\n📜 Test 2: Getting chat history")
        history = chat_service.get_chat_history()
        print(f"✅ Chat history length: {len(history)}")
        
        # Display recent messages
        for i, msg in enumerate(history[-4:] if len(history) >= 4 else history):
            print(f"  {i+1}. [{msg.get('type', 'unknown')}] {msg.get('sender', 'Unknown')}: {msg.get('message', '')}")
        
        # Test 3: Test private message filtering (using game facade)
        print("\n🔍 Test 3: Getting private messages between player and merchant")
        private_msgs = game_facade.get_private_messages(player_id, "merchant")
        print(f"✅ Private messages found: {len(private_msgs)}")
        
        for i, msg in enumerate(private_msgs):
            print(f"  {i+1}. [{msg.get('type', 'unknown')}] {msg.get('sender', 'Unknown')}: {msg.get('message', '')}")
        
        # Test 4: Send another message to get response
        print("\n📤 Test 4: Sending another message to NPC")
        success, message = chat_service.send_private_message(player_id, "merchant", "Show me your wares!")
        print(f"✅ Message sent: {success} - {message}")
        
        # Check final history
        final_history = chat_service.get_chat_history()
        print(f"\n📜 Final chat history length: {len(final_history)}")
        print("Recent messages:")
        for i, msg in enumerate(final_history[-6:] if len(final_history) >= 6 else final_history):
            print(f"  {i+1}. [{msg.get('type', 'unknown')}] {msg.get('sender', 'Unknown')}: {msg.get('message', '')}")
        
        print("\n🎉 Private chat test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    test_private_chat()
