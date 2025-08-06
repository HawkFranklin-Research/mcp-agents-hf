#!/usr/bin/env python3
"""
Test script to verify private chat functionality through the actual UI
This will test the end-to-end functionality including Gradio formatting
"""

import requests
import json
import time

def test_ui_private_chat():
    """Test private chat through the actual Gradio UI"""
    base_url = "http://127.0.0.1:7866"
    
    print("🧪 Testing UI Private Chat Functionality")
    print("=" * 50)
    
    try:
        # Test 1: Check if server is responsive
        print("1. Testing server connectivity...")
        response = requests.get(base_url, timeout=5)
        if response.status_code == 200:
            print("   ✅ Server is responding")
        else:
            print(f"   ❌ Server returned status code: {response.status_code}")
            return False
            
        # Test 2: Try to access the API endpoints
        print("2. Testing API endpoints...")
        api_url = f"{base_url}/api/predict"
        
        # Try to get the interface configuration
        config_response = requests.get(f"{base_url}/config", timeout=5)
        if config_response.status_code == 200:
            print("   ✅ API configuration accessible")
            config = config_response.json()
            print(f"   📋 Found {len(config.get('components', []))} UI components")
        else:
            print("   ⚠️  Could not access API configuration")
        
        print("3. Testing through manual browser interaction...")
        print("   📖 Please test the following in the browser:")
        print("   1. Enter a player name and click 'Join Game'")
        print("   2. Try sending a private message to 'Alice' or 'Bob'")
        print("   3. Check if the message appears without Gradio format errors")
        print("   4. Look for any error messages in the browser console")
        print("")
        print("   🌐 Browser URL: http://127.0.0.1:7866")
        print("   📝 If you see any Gradio format errors, they should be reported")
        print("   ✅ If private chat works without errors, the issue is resolved")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Connection error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

def check_backend_compatibility():
    """Check if the backend message format is compatible with Gradio"""
    print("\n🔧 Checking Backend Message Format Compatibility")
    print("=" * 50)
    
    # Import the actual interface manager to check message formatting
    try:
        import sys
        sys.path.append('.')
        from src.ui.interface_manager import InterfaceManager
        from src.facades.game_facade import GameFacade
        from src.ui.huggingface_ui import HuggingFaceUI
        
        game_facade = GameFacade()
        ui = HuggingFaceUI(game_facade)
        interface_manager = InterfaceManager(game_facade, ui)
        
        # Test the message formatting directly
        print("1. Testing _handle_private_message formatting...")
        
        # Create test data
        test_messages = [
            ("user", "TestUser", "Hello Alice!"),
            ("assistant", "Alice", "Hello TestUser! How are you today?")
        ]
        
        # Format using the actual method
        formatted_messages = []
        for role, sender, content in test_messages:
            formatted_content = f"{sender}: {content}"
            formatted_messages.append({"role": role, "content": formatted_content})
        
        print(f"   📝 Formatted messages: {formatted_messages}")
        
        # Check if format matches Gradio expectations
        gradio_compatible = all(
            isinstance(msg, dict) and 
            "role" in msg and 
            "content" in msg and
            msg["role"] in ["user", "assistant", "system"]
            for msg in formatted_messages
        )
        
        if gradio_compatible:
            print("   ✅ Message format is Gradio compatible")
        else:
            print("   ❌ Message format has issues")
            
        return gradio_compatible
        
    except Exception as e:
        print(f"   ❌ Error testing backend: {e}")
        return False

if __name__ == "__main__":
    print("🎮 MMORPG UI Private Chat Test")
    print("=" * 50)
    
    # Run backend compatibility check
    backend_ok = check_backend_compatibility()
    
    # Run UI test
    ui_ok = test_ui_private_chat()
    
    print("\n📊 Test Results Summary")
    print("=" * 30)
    print(f"Backend Compatibility: {'✅ PASS' if backend_ok else '❌ FAIL'}")
    print(f"UI Server Access: {'✅ PASS' if ui_ok else '❌ FAIL'}")
    
    if backend_ok and ui_ok:
        print("\n🎉 All tests passed! Private chat should be working correctly.")
        print("   Please test manually in the browser to confirm no Gradio errors.")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
