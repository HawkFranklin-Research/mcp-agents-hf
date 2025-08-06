#!/usr/bin/env python3
"""
Final verification script with detailed logging for keyboard and private chat debugging.
"""

import time
import json
from src.facades.game_facade import GameFacade
from src.core.game_engine import get_game_engine

def create_manual_test_scenario():
    """Create a test scenario for manual testing in the browser."""
    print("🎭 Creating Manual Test Scenario")
    print("=" * 60)
    
    try:
        facade = GameFacade()
        
        # Create test players for private chat testing
        test_players = []
        for i in range(2):
            player_id = facade.join_game(f"TestPlayer{i+1}")
            test_players.append(player_id)
            print(f"✅ Created TestPlayer{i+1}: {player_id}")
        
        # Move players to interesting positions
        print("\n🚶 Positioning test players...")
        
        # Move TestPlayer1 near NPCs
        facade.move_player(test_players[0], "right")
        facade.move_player(test_players[0], "right")
        
        # Move TestPlayer2 close to TestPlayer1
        facade.move_player(test_players[1], "right")
        facade.move_player(test_players[1], "down")
        
        # Test proximity
        print(f"\n👥 Proximity test for TestPlayer1:")
        proximity = facade.get_proximity_info(test_players[0])
        nearby = proximity.get("nearby_entities", [])
        for entity in nearby:
            print(f"   - {entity.get('name', entity.get('id'))}")
        
        print(f"\n📋 Manual Testing Instructions:")
        print(f"   1. Open http://localhost:7865 in your browser")
        print(f"   2. Join game as 'ManualTester'")
        print(f"   3. You'll see TestPlayer1 and TestPlayer2 already in game")
        print(f"   4. Test WASD/Arrow keys - should move immediately")
        print(f"   5. Move near TestPlayer1 or TestPlayer2")
        print(f"   6. Private chat dropdown should appear")
        print(f"   7. Test private messaging with test players")
        
        return test_players
        
    except Exception as e:
        print(f"❌ Test scenario creation failed: {str(e)}")
        return []

def monitor_game_events():
    """Monitor and log game events for debugging."""
    print("\n📊 Real-time Game Event Monitor")
    print("=" * 60)
    print("Monitoring game state... (Press Ctrl+C to stop)")
    
    try:
        facade = GameFacade()
        engine = get_game_engine()
        
        last_player_count = 0
        last_chat_count = 0
        
        while True:
            try:
                # Monitor player activity
                all_players = facade.get_all_players()
                current_player_count = len(all_players)
                
                if current_player_count != last_player_count:
                    print(f"\n🎮 Player count changed: {last_player_count} → {current_player_count}")
                    for player in all_players.values():
                        print(f"   - {player.name} at ({player.x}, {player.y})")
                    last_player_count = current_player_count
                
                # Monitor chat activity
                chat_history = facade.get_chat_history(50)
                current_chat_count = len(chat_history)
                
                if current_chat_count != last_chat_count:
                    new_messages = chat_history[last_chat_count:]
                    for msg in new_messages:
                        msg_type = msg.get('type', 'public')
                        sender = msg.get('sender', 'System')
                        content = msg.get('message', '')
                        timestamp = msg.get('timestamp', '')
                        
                        if msg_type == 'private':
                            target = msg.get('target', 'Unknown')
                            print(f"💬 [{timestamp}] PRIVATE {sender} → {target}: {content}")
                        else:
                            print(f"📢 [{timestamp}] PUBLIC {sender}: {content}")
                    
                    last_chat_count = current_chat_count
                
                time.sleep(2)  # Check every 2 seconds
                
            except KeyboardInterrupt:
                print(f"\n🛑 Monitoring stopped by user")
                break
            except Exception as e:
                print(f"⚠️ Monitor error: {e}")
                time.sleep(1)
                
    except Exception as e:
        print(f"❌ Monitor setup failed: {str(e)}")

def generate_debug_report():
    """Generate a comprehensive debug report."""
    print("\n📋 Generating Debug Report")
    print("=" * 60)
    
    try:
        facade = GameFacade()
        engine = get_game_engine()
        
        report = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "server_status": "running",
            "players": {},
            "npcs": {},
            "chat_recent": [],
            "system_status": {}
        }
        
        # Gather player data
        all_players = facade.get_all_players()
        for player_id, player in all_players.items():
            report["players"][player_id] = {
                "name": player.name,
                "position": {"x": player.x, "y": player.y},
                "level": player.level,
                "type": player.type
            }
        
        # Gather NPC data
        all_npcs = facade.get_all_npcs()
        for npc_id, npc in all_npcs.items():
            report["npcs"][npc_id] = {
                "name": npc.get("name", "Unknown"),
                "position": {"x": npc.get("x", 0), "y": npc.get("y", 0)},
                "type": npc.get("type", "static")
            }
        
        # Gather recent chat
        chat_history = facade.get_chat_history(10)
        report["chat_recent"] = chat_history
        
        # Gather system status
        try:
            system_status = facade.get_system_status()
            report["system_status"] = system_status
        except:
            report["system_status"] = {"error": "Could not fetch system status"}
        
        # Save report
        report_file = f"debug_report_{int(time.time())}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"✅ Debug report saved to: {report_file}")
        print(f"📊 Summary:")
        print(f"   - Players: {len(report['players'])}")
        print(f"   - NPCs: {len(report['npcs'])}")
        print(f"   - Recent chat messages: {len(report['chat_recent'])}")
        
        return report_file
        
    except Exception as e:
        print(f"❌ Debug report generation failed: {str(e)}")
        return None

def main():
    """Main debug verification function."""
    print("🔧 Final Keyboard & Private Chat Verification")
    print("=" * 70)
    
    print("\n🎯 Verification Options:")
    print("1. Create manual test scenario")
    print("2. Monitor real-time game events")
    print("3. Generate debug report")
    print("4. All of the above")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice in ["1", "4"]:
        test_players = create_manual_test_scenario()
    
    if choice in ["3", "4"]:
        report_file = generate_debug_report()
    
    if choice in ["2", "4"]:
        print(f"\n⚠️ Starting real-time monitor...")
        print(f"Open browser at http://localhost:7865 and test features")
        time.sleep(2)
        monitor_game_events()
    
    print(f"\n✅ Verification complete!")
    print(f"🌐 Application: http://localhost:7865")
    print(f"💡 Remember to test:")
    print(f"   - WASD/Arrow keys for movement")
    print(f"   - Spacebar for special actions")
    print(f"   - Private chat when near other entities")

if __name__ == "__main__":
    main()
