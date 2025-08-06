"""
Unit Tests for Game Engine - Testing core engine functionality.
"""

import pytest
import threading
import time
from unittest.mock import Mock, patch, MagicMock
from src.core.game_engine import GameEngine, get_game_engine
from src.core.world import GameWorld
from src.services.player_service import PlayerService
from src.services.chat_service import ChatService
from src.services.npc_service import NPCService
from src.services.mcp_service import MCPService
from src.services.plugin_service import PluginService


@pytest.mark.unit
class TestGameEngine:
    """Test cases for the GameEngine class."""
    
    def test_singleton_pattern(self, test_game_engine):
        """Test that GameEngine follows singleton pattern."""
        engine1 = GameEngine()
        engine2 = GameEngine()
        engine3 = get_game_engine()
        assert engine1 is engine2
        assert engine2 is engine3
    
    def test_singleton_thread_safety(self, test_game_engine):
        """Test singleton pattern is thread-safe."""
        engines = []
        
        def create_engine():
            engines.append(GameEngine())
        
        threads = [threading.Thread(target=create_engine) for _ in range(10)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        
        # All instances should be the same
        assert all(engine is engines[0] for engine in engines)
    
    def test_engine_initialization(self, test_game_engine):
        """Test proper engine initialization."""
        engine = test_game_engine
        assert engine is not None
        assert hasattr(engine, '_game_world')
        assert hasattr(engine, '_player_service')
        assert hasattr(engine, '_chat_service')
        assert hasattr(engine, '_npc_service')
        assert hasattr(engine, '_mcp_service')
        assert hasattr(engine, '_plugin_service')
        assert isinstance(engine._game_world, GameWorld)
        assert isinstance(engine._player_service, PlayerService)
    
    def test_service_registration(self, test_game_engine):
        """Test service registration functionality."""
        engine = test_game_engine
        mock_service = Mock()
        
        result = engine.register_service('test_service', mock_service)
        assert result is True
        assert engine.get_service('test_service') is mock_service
    
    def test_service_registration_error_handling(self, test_game_engine):
        """Test service registration with errors."""
        engine = test_game_engine
        
        # Mock the services dict to raise an exception
        with patch.object(engine, '_services', side_effect=Exception("Test error")):
            result = engine.register_service('failing_service', Mock())
            assert result is False
    
    def test_get_nonexistent_service(self, test_game_engine):
        """Test getting a service that doesn't exist."""
        engine = test_game_engine
        assert engine.get_service('nonexistent') is None
    
    def test_convenience_service_getters(self, test_game_engine):
        """Test convenience methods for getting services."""
        engine = test_game_engine
        
        assert engine.get_player_service() is engine._player_service
        assert engine.get_chat_service() is engine._chat_service
        assert engine.get_npc_service() is engine._npc_service
        assert engine.get_mcp_service() is engine._mcp_service
        assert engine.get_plugin_service() is engine._plugin_service
        assert engine.get_world() is engine._game_world
    
    def test_engine_start_stop_cycle(self, test_game_engine):
        """Test starting and stopping the engine."""
        engine = test_game_engine
        
        # Initially not running
        assert not engine.is_running()
        
        # Start engine
        with patch.object(engine._plugin_service, 'set_game_context'), \
             patch.object(engine._plugin_service, 'load_plugins', return_value=2), \
             patch.object(engine, '_initialize_world'):
            result = engine.start()
            assert result is True
            assert engine.is_running()
        
        # Try starting again (should return True but not restart)
        result = engine.start()
        assert result is True
        assert engine.is_running()
        
        # Stop engine
        with patch.object(engine._plugin_service, 'get_loaded_plugins', return_value=['plugin1', 'plugin2']), \
             patch.object(engine._plugin_service, 'unload_plugin') as mock_unload:
            result = engine.stop()
            assert result is True
            assert not engine.is_running()
            assert mock_unload.call_count == 2
    
    def test_engine_start_with_error(self, test_game_engine):
        """Test engine start with initialization error."""
        engine = test_game_engine
        
        with patch.object(engine._plugin_service, 'set_game_context', side_effect=Exception("Init error")):
            result = engine.start()
            assert result is False
            assert not engine.is_running()
    
    def test_engine_stop_with_error(self, test_game_engine):
        """Test engine stop with error during shutdown."""
        engine = test_game_engine
        engine._running = True  # Set as running
        
        with patch.object(engine._plugin_service, 'get_loaded_plugins', side_effect=Exception("Stop error")):
            result = engine.stop()
            assert result is False
    
    def test_world_initialization_error_handling(self, test_game_engine):
        """Test world initialization with errors."""
        engine = test_game_engine
        
        with patch.object(engine._npc_service, 'register_npc', side_effect=Exception("NPC error")):
            # Should not raise exception, just print error
            engine._initialize_world()
    
    def test_get_engine_status_success(self, test_game_engine):
        """Test getting engine status successfully."""
        engine = test_game_engine
        engine._running = True
        
        # Mock service data
        mock_players = {'player1': Mock(), 'player2': Mock()}
        mock_players['player1'].is_active.return_value = True
        mock_players['player2'].is_active.return_value = False
        
        mock_npcs = {'npc1': Mock(), 'npc2': Mock()}
        mock_plugins = ['plugin1', 'plugin2']
        mock_messages = [Mock() for _ in range(3)]
        
        with patch.object(engine._player_service, 'get_all_players', return_value=mock_players), \
             patch.object(engine._npc_service, 'get_all_npcs', return_value=mock_npcs), \
             patch.object(engine._plugin_service, 'get_loaded_plugins', return_value=mock_plugins), \
             patch.object(engine._chat_service, 'get_recent_messages', return_value=mock_messages), \
             patch.object(engine._game_world, 'get_world_state', return_value={'test': 'state'}):
            
            status = engine.get_engine_status()
            
            assert status['running'] is True
            assert 'player' in status['services']
            assert 'chat' in status['services']
            assert status['statistics']['total_players'] == 2
            assert status['statistics']['active_players'] == 1
            assert status['statistics']['total_npcs'] == 2
            assert status['statistics']['loaded_plugins'] == 2
            assert status['statistics']['recent_messages'] == 3
            assert status['loaded_plugins'] == mock_plugins
            assert status['world_state'] == {'test': 'state'}
    
    def test_get_engine_status_error(self, test_game_engine):
        """Test getting engine status with error."""
        engine = test_game_engine
        
        with patch.object(engine._player_service, 'get_all_players', side_effect=Exception("Service error")):
            status = engine.get_engine_status()
            
            assert 'error' in status
            assert status['error'] == 'Service error'
            assert 'running' in status
    
    def test_engine_services_initialization_order(self, test_game_engine):
        """Test that services are initialized in correct order."""
        engine = test_game_engine
        
        # Verify all services are properly initialized and registered
        assert engine.get_service('player') is not None
        assert engine.get_service('chat') is not None
        assert engine.get_service('npc') is not None
        assert engine.get_service('mcp') is not None
        assert engine.get_service('plugin') is not None
        
        # Verify services have correct dependencies
        assert engine._chat_service._game_world is engine._game_world
        assert engine._player_service._world is engine._game_world
        assert engine._npc_service._game_world is engine._game_world


@pytest.mark.integration
class TestGameEngineIntegration:
    """Integration tests for GameEngine with real services."""
    
    def test_full_engine_lifecycle(self, test_game_engine):
        """Test complete engine lifecycle from start to stop."""
        engine = test_game_engine
        
        # Start the engine
        assert engine.start()
        assert engine.is_running()
        
        # Verify services are working
        player_service = engine.get_player_service()
        assert player_service is not None
        
        # Stop the engine
        assert engine.stop()
        assert not engine.is_running()
    
    def test_multiple_start_stop_cycles(self, test_game_engine):
        """Test multiple start/stop cycles work correctly."""
        engine = test_game_engine
        
        for _ in range(3):
            assert engine.start()
            assert engine.is_running()
            assert engine.stop()
            assert not engine.is_running()
    
    @pytest.mark.performance
    def test_engine_performance_benchmarks(self, test_game_engine, performance_timer):
        """Test engine performance meets benchmarks."""
        engine = test_game_engine
        
        # Test startup time
        with performance_timer("engine_startup"):
            engine.start()
        
        # Test status retrieval time
        with performance_timer("status_retrieval"):
            status = engine.get_engine_status()
        
        # Test service access time
        with performance_timer("service_access"):
            for _ in range(100):
                engine.get_player_service()
                engine.get_chat_service()
                engine.get_npc_service()
        
        # Test shutdown time
        with performance_timer("engine_shutdown"):
            engine.stop()


@pytest.mark.stress
class TestGameEngineStress:
    """Stress tests for GameEngine under load."""
    
    def test_concurrent_service_access(self, test_game_engine, thread_pool):
        """Test concurrent access to services."""
        engine = test_game_engine
        
        def access_services():
            for _ in range(10):
                engine.get_player_service()
                engine.get_chat_service()
                engine.get_npc_service()
                engine.get_mcp_service()
                engine.get_plugin_service()
        
        # Run multiple threads accessing services
        futures = [thread_pool.submit(access_services) for _ in range(5)]
        
        # All should complete without error
        for future in futures:
            future.result()
    
    def test_rapid_start_stop_cycles(self, test_game_engine):
        """Test rapid start/stop cycles don't cause issues."""
        engine = test_game_engine
        
        for _ in range(10):
            engine.start()
            engine.stop()
        
        # Engine should still be functional
        assert engine.start()
        assert engine.is_running()
        assert engine.stop()


@pytest.mark.error_handling
class TestGameEngineErrorHandling:
    """Error handling tests for GameEngine."""
    
    def test_service_initialization_failure(self):
        """Test handling of service initialization failures."""
        # Reset singleton for clean test
        GameEngine._instance = None
        
        with patch('src.core.game_engine.PlayerService', side_effect=Exception("Service init failed")):
            # Should handle initialization gracefully
            try:
                engine = GameEngine()
                # Test should pass even if service init fails
            except Exception as e:
                pytest.fail(f"Engine initialization should handle service failures gracefully: {e}")
    
    def test_world_access_when_not_initialized(self, test_game_engine):
        """Test accessing world when not properly initialized."""
        engine = test_game_engine
        
        # Clear the world reference
        engine._game_world = None
        
        # Should handle gracefully
        world = engine.get_world()
        assert world is None
    
    def test_service_registration_with_none(self, test_game_engine):
        """Test registering None as a service."""
        engine = test_game_engine
        
        result = engine.register_service('null_service', None)
        assert result is True
        assert engine.get_service('null_service') is None
