#!/usr/bin/env python3
"""
Test script for Weather Oracle (MCP) functionality
"""

import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_weather_oracle():
    try:
        from src.addons.weather_oracle_addon import weather_oracle_service
        
        print("🌤️ Testing Weather Oracle (MCP)...")
        
        # Test player ID
        player_id = "test_player_123"
        
        print("\n🌍 Testing Weather Query...")
        # Test weather queries
        result1 = weather_oracle_service.handle_command(player_id, "weather Berlin, Germany")
        print(f"🌤️ Weather Berlin result: {result1}")
        
        result2 = weather_oracle_service.handle_command(player_id, "weather Tokyo")
        print(f"🌤️ Weather Tokyo result: {result2}")
        
        print("\n🔌 Testing MCP Connection...")
        # Test MCP connection
        connect_result = weather_oracle_service.handle_command(player_id, "connect")
        print(f"🔗 Connect result: {connect_result}")
        
        print("\n📊 Testing Status Check...")
        # Test status check
        status_result = weather_oracle_service.handle_command(player_id, "status")
        print(f"📈 Status result: {status_result}")
        
        print("\n❓ Testing Help Command...")
        help_result = weather_oracle_service.handle_command(player_id, "help")
        print(f"💡 Help result: {help_result}")
        
        print("\n🌦️ Testing Various Locations...")
        locations = ["London, UK", "New York, USA", "Sydney, Australia"]
        for location in locations:
            result = weather_oracle_service.handle_command(player_id, f"weather {location}")
            print(f"🌍 {location}: {result.split(chr(10))[0]}...")  # First line only
        
        print("\n✅ Weather Oracle test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_weather_oracle()
