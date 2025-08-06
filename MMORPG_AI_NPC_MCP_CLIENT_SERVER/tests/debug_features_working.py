#!/usr/bin/env python3
"""
Working debug script to test keyboard controls and private chat functionality.
"""

import time
import requests
from src.facades.game_facade import GameFacade

def test_keyboard_functionality():
    """Test keyboard controls with correct methods."""
    print("🎮 Testing Keyboard Controls Functionality")
    print("=" * 60)
    
    try:
        # Initialize game facade
        facade = GameFacade()
        
        # Create test player
        player_id = facade.join_game("KeyboardDebugger")
        print(f"✅ Test player created: {player_id}")
        
        # Get initial player stats (contains position)
        initial_stats = facade.get_player_stats(player_id)
        print(f"📍 Initial position: ({initial_stats.get('x', 0)}, {initial_stats.get('y', 0)})")
        
        # Test all movement directions
        movements = [
            ("up", "🔼", "w"),
            ("down", "🔽", "s"), 
            ("left", "◀️", "a"),
            ("right", "▶️", "d")
        ]
        
        print("\n🎯 Testing movement commands (backend):")
        for direction, icon, key in movements:
            try:
                print(f"   {icon} Testing {direction} movement (key: {key})...")
                success, new_position, events = facade.move_player(player_id, direction)
                
                if success:
                    print(f"      ✅ Success - New position: ({new_position.get('x', 0)}, {new_position.get('y', 0)})")
                    if events:
                        print(f"      📝 Events: {', '.join(events[:2])}")  # Show first 2 events
                else:
                    print(f"      ❌ Failed - Movement blocked or invalid")
                    
                time.sleep(0.3)  # Small delay between movements
                
            except Exception as e:
                print(f"      ❌ Error: {str(e)}")
        
        # Test action command (spacebar)
        print(f"\n⚡ Testing special action (spacebar)...")
        try:
            result = facade.handle_action(player_id)
            print(f"   ✅ Result: {result}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Cleanup
        facade.leave_game(player_id)
        print(f"\n🧹 Cleanup: Player {player_id} removed")
        
        return True
        
    except Exception as e:
        print(f"❌ Keyboard test failed: {str(e)}")
        return False

def test_private_chat_functionality():
    """Test private chat with correct initialization."""
    print("\n💬 Testing Private Chat Functionality")
    print("=" * 60)
    
    try:
        # Initialize services correctly
        facade = GameFacade()
        
        # Create test players
        player1_id = facade.join_game("ChatTester1")
        player2_id = facade.join_game("ChatTester2")
        print(f"✅ Test players created: {player1_id}, {player2_id}")
        
        # Move players close to each other
        print(f"\n📍 Moving players close to each other...")
        facade.move_player(player1_id, "right")
        facade.move_player(player1_id, "right")
        facade.move_player(player2_id, "right")
        
        # Test proximity detection
        print(f"\n👥 Testing proximity detection...")
        try:
            proximity = facade.get_proximity_info(player1_id)
            nearby = proximity.get("nearby_entities", [])
            print(f"   ✅ Player1 found {len(nearby)} nearby entities")
            for entity in nearby:
                print(f"      - {entity.get('name', 'Unknown')} ({entity.get('id', 'No ID')})")
        except Exception as e:
            print(f"   ❌ Proximity detection error: {str(e)}")
        
        # Test private message sending
        print(f"\n📤 Testing private message sending...")
        try:
            result = facade.send_private_message(
                sender_id=player1_id,
                target_id=player2_id,
                message="Hello from debug test!"
            )
            print(f"   {'✅ Message sent successfully' if result else '❌ Message failed to send'}")
        except Exception as e:
            print(f"   ❌ Send error: {str(e)}")
        
        # Test message retrieval
        print(f"\n📥 Testing private message retrieval...")
        try:
            messages = facade.get_private_messages(player1_id, player2_id)
            print(f"   ✅ Retrieved {len(messages)} messages")
            for i, msg in enumerate(messages[-2:], 1):  # Show last 2 messages
                sender = msg.get('sender_id', 'Unknown')[:8]  # First 8 chars of ID
                content = msg.get('message', 'No content')
                timestamp = msg.get('timestamp', 'No time')
                print(f"      {i}. [{timestamp}] {sender}...: {content}")
        except Exception as e:
            print(f"   ❌ Retrieval error: {str(e)}")
        
        # Test public chat
        print(f"\n💬 Testing public chat...")
        try:
            result = facade.send_chat_message(player1_id, "Hello from debug test!")
            print(f"   {'✅ Public message sent' if result else '❌ Public message failed'}")
            
            history = facade.get_chat_history(3)
            print(f"   ✅ Retrieved {len(history)} chat records")
        except Exception as e:
            print(f"   ❌ Public chat error: {str(e)}")
        
        # Cleanup
        facade.leave_game(player1_id)
        facade.leave_game(player2_id)
        print(f"\n🧹 Cleanup: Test players removed")
        
        return True
        
    except Exception as e:
        print(f"❌ Private chat test failed: {str(e)}")
        return False

def test_server_connectivity():
    """Test server connectivity and JavaScript integration."""
    print("\n🌐 Testing Server Connectivity and JavaScript Integration")
    print("=" * 60)
    
    try:
        # Test main application URL (correct port)
        print("📡 Testing main application...")
        response = requests.get("http://localhost:7865", timeout=10)
        print(f"   Status: {'✅ Online' if response.status_code == 200 else '❌ Error'}")
        print(f"   Response time: {response.elapsed.total_seconds():.2f}s")
        print(f"   Content length: {len(response.content)} bytes")
        
        # Check if Gradio interface is responding
        print("\n🖥️ Testing Gradio interface...")
        if "gradio" in response.text.lower():
            print("   ✅ Gradio interface detected")
        else:
            print("   ⚠️ Gradio interface not clearly detected")
        
        # Check for keyboard script presence (detailed)
        print("\n⌨️ Checking keyboard script integration...")
        page_content = response.text.lower()
        
        keyboard_indicators = [
            ("gamekeyboard", "Game keyboard object"),
            ("wasd", "WASD controls"),
            ("arrow", "Arrow key controls"),
            ("keydown", "Key event handler"),
            ("button.click", "Button click simulation")
        ]
        
        keyboard_found = 0
        for indicator, description in keyboard_indicators:
            if indicator in page_content:
                print(f"   ✅ {description} detected")
                keyboard_found += 1
            else:
                print(f"   ❌ {description} not found")
        
        print(f"   📊 Keyboard integration: {keyboard_found}/{len(keyboard_indicators)} components found")
        
        # Check for private chat elements (detailed)
        print("\n💬 Checking private chat integration...")
        chat_indicators = [
            ("private", "Private chat elements"),
            ("nearby entities", "Proximity detection"),
            ("start chat", "Chat initiation"),
            ("dropdown", "Entity selection dropdown"),
            ("chatbot", "Chat interface")
        ]
        
        chat_found = 0
        for indicator, description in chat_indicators:
            if indicator in page_content:
                print(f"   ✅ {description} detected")
                chat_found += 1
            else:
                print(f"   ❌ {description} not found")
        
        print(f"   📊 Private chat integration: {chat_found}/{len(chat_indicators)} components found")
        
        # Check for dynamic features
        print("\n🎨 Checking dynamic features...")
        dynamic_indicators = [
            ("player glow", "Player highlighting"),
            ("status line", "Game status display"),
            ("fantasy realm", "Game world title"),
            ("level", "Player level display")
        ]
        
        dynamic_found = 0
        for indicator, description in dynamic_indicators:
            if indicator in page_content:
                print(f"   ✅ {description} detected")
                dynamic_found += 1
            else:
                print(f"   ⚠️ {description} not found (may be dynamic)")
        
        print(f"   📊 Dynamic features: {dynamic_found}/{len(dynamic_indicators)} components found")
        
        return True
        
    except Exception as e:
        print(f"❌ Server connectivity test failed: {str(e)}")
        return False

def test_ui_interactions():
    """Test specific UI interaction scenarios."""
    print("\n🎯 Testing UI Interaction Scenarios")
    print("=" * 60)
    
    try:
        facade = GameFacade()
        
        # Scenario 1: Join game and check stats
        print("📝 Scenario 1: Join game and check player stats")
        player_id = facade.join_game("UITester")
        stats = facade.get_player_stats(player_id)
        print(f"   ✅ Player stats: Level {stats.get('level', 0)}, Position ({stats.get('x', 0)}, {stats.get('y', 0)})")
        
        # Scenario 2: Movement and position tracking
        print("\n📝 Scenario 2: Movement and position tracking")
        for direction in ["right", "down", "left", "up"]:
            success, pos, events = facade.move_player(player_id, direction)
            if success:
                print(f"   ✅ Moved {direction} to ({pos.get('x', 0)}, {pos.get('y', 0)})")
            else:
                print(f"   ❌ Move {direction} failed")
        
        # Scenario 3: Proximity and NPC interaction
        print("\n📝 Scenario 3: Proximity detection and NPC interaction")
        proximity = facade.get_proximity_info(player_id)
        nearby = proximity.get("nearby_entities", [])
        print(f"   📡 Found {len(nearby)} nearby entities")
        
        if nearby:
            print(f"   🎯 Attempting interaction with first entity...")
            action_result = facade.handle_action(player_id)
            print(f"   ✅ Action result: {action_result}")
        else:
            print(f"   ℹ️ No entities nearby for interaction")
        
        # Cleanup
        facade.leave_game(player_id)
        print(f"\n🧹 Cleanup: UI test player removed")
        
        return True
        
    except Exception as e:
        print(f"❌ UI interaction test failed: {str(e)}")
        return False

def main():
    """Run comprehensive debug tests with improved diagnostics."""
    print("🔍 MMORPG Features Debug Test - Enhanced")
    print("=" * 60)
    print("Testing keyboard controls and private chat functionality...")
    
    # Run all tests
    keyboard_ok = test_keyboard_functionality()
    chat_ok = test_private_chat_functionality()
    server_ok = test_server_connectivity()
    ui_ok = test_ui_interactions()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE TEST SUMMARY")
    print("=" * 60)
    print(f"🎮 Keyboard Controls:    {'✅ PASS' if keyboard_ok else '❌ FAIL'}")
    print(f"💬 Private Chat:         {'✅ PASS' if chat_ok else '❌ FAIL'}")
    print(f"🌐 Server Connectivity:  {'✅ PASS' if server_ok else '❌ FAIL'}")
    print(f"🎯 UI Interactions:      {'✅ PASS' if ui_ok else '❌ FAIL'}")
    
    total_passed = sum([keyboard_ok, chat_ok, server_ok, ui_ok])
    print(f"\n📈 Overall Score: {total_passed}/4 tests passed")
    
    if total_passed >= 3:
        print("\n🎉 Most features working! Ready for user testing.")
        print("\n💡 Next steps:")
        print("   1. Open http://localhost:7865 in browser")
        print("   2. Join the game with a player name")
        print("   3. Test keyboard controls (WASD/Arrow keys)")
        print("   4. Move near other players/NPCs to test private chat")
        print("   5. Check browser console for any JavaScript errors")
    else:
        print("\n⚠️ Some critical features need attention.")
        print("   - Check backend service initialization")
        print("   - Verify game engine is properly started")
        print("   - Ensure all dependencies are installed")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
