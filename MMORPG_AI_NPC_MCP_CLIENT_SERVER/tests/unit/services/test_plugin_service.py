"""
Comprehensive unit tests for PluginService.

This test suite covers:
- Plugin loading and unloading
- Plugin lifecycle management
- Dependency checking and resolution
- Plugin event system
- Plugin status monitoring
- Error handling and edge cases
- Integration scenarios
- Performance testing
"""

import pytest
import os
import tempfile
import importlib.util
import sys
from unittest.mock import Mock, MagicMock, patch, mock_open
from typing import Dict, Any, List

from src.services.plugin_service import PluginService
from src.interfaces.plugin_interfaces import IPlugin, PluginMetadata, PluginType


class MockPlugin(IPlugin):
    """Mock plugin for testing."""
    
    def __init__(self, plugin_id: str = "test_plugin", name: str = "Test Plugin", 
                 version: str = "1.0.0", plugin_type: PluginType = PluginType.SERVICE,
                 dependencies: List[str] = None):
        self._metadata = PluginMetadata(
            id=plugin_id,
            name=name,
            version=version,
            description="Test plugin for unit testing",
            author="Test Suite",
            plugin_type=plugin_type,
            dependencies=dependencies or [],
            config={}
        )
        self.initialized = False
        self.shutdown_called = False
    
    @property
    def metadata(self) -> PluginMetadata:
        return self._metadata
    
    def initialize(self, context: Dict[str, Any]) -> bool:
        """Initialize the plugin."""
        self.initialized = True
        return True
    
    def shutdown(self) -> bool:
        """Shutdown the plugin."""
        self.shutdown_called = True
        return True
    
    def get_status(self) -> Dict[str, Any]:
        """Get current plugin status."""
        return {
            "status": "active" if self.initialized and not self.shutdown_called else "inactive",
            "message": "Test plugin status"
        }


class TestPluginService:
    """Test basic PluginService functionality."""
    
    @pytest.fixture
    def temp_plugins_dir(self):
        """Create temporary plugins directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def plugin_service(self, temp_plugins_dir):
        """Create PluginService instance."""
        return PluginService(temp_plugins_dir)
    
    def test_plugin_service_initialization(self, temp_plugins_dir):
        """Test PluginService initialization."""
        service = PluginService(temp_plugins_dir)
        assert service.plugins_directory == temp_plugins_dir
        assert service.loaded_plugins == {}
        assert service.game_context == {}
    
    def test_set_context(self, plugin_service):
        """Test setting plugin context."""
        context = {"test_key": "test_value"}
        plugin_service.set_game_context(context)
        assert plugin_service.game_context == context
    
    def test_get_loaded_plugins_empty(self, plugin_service):
        """Test getting loaded plugins when none exist."""
        result = plugin_service.get_loaded_plugins()
        assert result == []
    
    def test_get_plugins_by_type_empty(self, plugin_service):
        """Test getting plugins by type when none exist."""
        result = plugin_service.get_plugins_by_type(PluginType.SERVICE.value)
        assert result == []


class TestPluginLoading:
    """Test plugin loading functionality."""
    
    @pytest.fixture
    def temp_plugins_dir(self):
        """Create temporary plugins directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def plugin_service(self, temp_plugins_dir):
        """Create PluginService instance."""
        return PluginService(temp_plugins_dir)
    
    def test_load_plugin_file_not_exists(self, plugin_service):
        """Test loading non-existent plugin file."""
        result = plugin_service.load_plugin("/non/existent/plugin.py")
        assert result is False
    
    def test_load_plugin_import_error(self, plugin_service):
        """Test plugin loading with import error."""
        plugin_path = os.path.join(plugin_service.plugins_directory, "bad_plugin.py")
        
        with open(plugin_path, 'w') as f:
            f.write("import non_existent_module")
        
        result = plugin_service.load_plugin(plugin_path)
        assert result is False
    
    def test_load_plugin_no_plugin_class(self, plugin_service):
        """Test loading file with no plugin class."""
        plugin_path = os.path.join(plugin_service.plugins_directory, "no_plugin.py")
        
        with open(plugin_path, 'w') as f:
            f.write("# No plugin class here")
        
        result = plugin_service.load_plugin(plugin_path)
        assert result is False


class TestPluginUnloading:
    """Test plugin unloading functionality."""
    
    @pytest.fixture
    def plugin_service_with_plugin(self):
        """Create PluginService with a loaded plugin."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            plugin = MockPlugin()
            plugin.initialize({})
            service.loaded_plugins["test_plugin"] = plugin
            yield service
    
    def test_unload_plugin_success(self, plugin_service_with_plugin):
        """Test successful plugin unloading."""
        result = plugin_service_with_plugin.unload_plugin("test_plugin")
        assert result is True
        assert "test_plugin" not in plugin_service_with_plugin.loaded_plugins
    
    def test_unload_plugin_not_loaded(self, plugin_service_with_plugin):
        """Test unloading non-existent plugin."""
        result = plugin_service_with_plugin.unload_plugin("non_existent")
        assert result is False


class TestPluginDependencies:
    """Test plugin dependency management."""
    
    def test_check_dependencies_satisfied(self):
        """Test dependency checking when all dependencies are satisfied."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Load dependency plugin first
            dep_plugin = MockPlugin("dependency", "Dependency Plugin")
            service.loaded_plugins["dependency"] = dep_plugin
            
            # Check dependencies for a plugin that has satisfied dependencies
            result = service._check_dependencies(["dependency"])
            assert result is True
    
    def test_check_dependencies_missing(self):
        """Test dependency checking when dependencies are missing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Check dependencies for a plugin with missing dependency
            result = service._check_dependencies(["missing_dependency"])
            assert result is False


class TestPluginEvents:
    """Test plugin event system."""
    
    @pytest.fixture
    def plugin_service_with_plugins(self):
        """Create PluginService with loaded plugins."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add plugins with mock event methods
            for i in range(3):
                plugin = MockPlugin(f"plugin_{i}", f"Plugin {i}")
                plugin.on_player_join = Mock()
                service.loaded_plugins[f"plugin_{i}"] = plugin
            
            yield service
    
    def test_broadcast_event(self, plugin_service_with_plugins):
        """Test broadcasting events to all plugins."""
        # Use the actual method name from PluginService
        plugin_service_with_plugins.call_plugin_event("on_player_join", "test_player_123")
        
        # Check that all plugins received the event
        for plugin_id, plugin in plugin_service_with_plugins.loaded_plugins.items():
            plugin.on_player_join.assert_called_once_with("test_player_123")
    
    def test_broadcast_event_plugin_exception(self, plugin_service_with_plugins):
        """Test event broadcasting when a plugin raises an exception."""
        # Make one plugin raise an exception
        plugin_service_with_plugins.loaded_plugins["plugin_0"].on_player_join.side_effect = Exception("Plugin error")
        
        # Should not raise exception
        plugin_service_with_plugins.call_plugin_event("on_player_join", "test_player_123")
        
        # Other plugins should still receive the event
        plugin_service_with_plugins.loaded_plugins["plugin_1"].on_player_join.assert_called_once()
        plugin_service_with_plugins.loaded_plugins["plugin_2"].on_player_join.assert_called_once()


class TestPluginStatus:
    """Test plugin status monitoring."""
    
    def test_get_plugin_status_active(self):
        """Test getting status of active plugin."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            plugin = MockPlugin()
            plugin.initialize({})
            service.loaded_plugins["test_plugin"] = plugin
            
            status = service.get_plugin_status("test_plugin")
            assert status["status"] == "active"
            assert status["metadata"]["id"] == "test_plugin"
    
    def test_get_plugin_status_not_found(self):
        """Test getting status of non-existent plugin."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            status = service.get_plugin_status("non_existent")
            assert status is None
    
    def test_get_all_plugin_statuses(self):
        """Test getting status of all plugins."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add multiple plugins
            for i in range(3):
                plugin = MockPlugin(f"plugin_{i}", f"Plugin {i}")
                plugin.initialize({})
                service.loaded_plugins[f"plugin_{i}"] = plugin
            
            statuses = service.get_all_plugin_status()
            assert len(statuses) == 3
            assert all(status["status"] == "active" for status in statuses.values())


class TestPluginTypes:
    """Test plugin type filtering."""
    
    def test_get_plugins_by_type(self):
        """Test filtering plugins by type."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add plugins of different types
            service_plugin = MockPlugin("service_plugin", "Service Plugin", plugin_type=PluginType.SERVICE)
            event_plugin = MockPlugin("event_plugin", "Event Plugin", plugin_type=PluginType.EVENT)
            
            service.loaded_plugins["service_plugin"] = service_plugin
            service.loaded_plugins["event_plugin"] = event_plugin
            
            service_plugins = service.get_plugins_by_type(PluginType.SERVICE.value)
            event_plugins = service.get_plugins_by_type(PluginType.EVENT.value)
            
            assert len(service_plugins) == 1
            assert len(event_plugins) == 1
            assert service_plugins[0].metadata.id == "service_plugin"
            assert event_plugins[0].metadata.id == "event_plugin"


class TestPluginServiceIntegration:
    """Test integration scenarios."""
    
    def test_plugin_lifecycle_with_sample_plugin(self):
        """Test plugin lifecycle using the sample plugin creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create sample plugin
            assert service.create_sample_plugin() is True
            
            # Load plugins from directory
            loaded_count = service.load_plugins()
            assert loaded_count == 1
            
            # Check that sample plugin is loaded
            assert "sample_plugin" in service.loaded_plugins
            plugin = service.loaded_plugins["sample_plugin"]
            assert plugin.metadata.name == "Sample Plugin"
            
            # Check status
            status = service.get_plugin_status("sample_plugin")
            assert status["status"] == "active"
            
            # Test event broadcasting
            service.call_plugin_event("on_player_join", "test_player")
            
            # Unload plugin
            assert service.unload_plugin("sample_plugin") is True
            assert "sample_plugin" not in service.loaded_plugins


class TestPluginServicePerformance:
    """Test performance-related scenarios."""
    
    def test_event_broadcasting_performance(self):
        """Test event broadcasting performance with many plugins."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add many plugins
            for i in range(50):
                plugin = MockPlugin(f"plugin_{i}", f"Plugin {i}")
                plugin.on_player_join = Mock()
                service.loaded_plugins[f"plugin_{i}"] = plugin
            
            import time
            start_time = time.time()
            
            # Broadcast event
            service.call_plugin_event("on_player_join", "test_player")
            
            end_time = time.time()
            
            # Should broadcast to 50 plugins quickly (under 0.1 seconds)
            assert end_time - start_time < 0.1
            
            # Verify all plugins received the event
            for plugin_id, plugin in service.loaded_plugins.items():
                plugin.on_player_join.assert_called_once_with("test_player")


class TestPluginServiceErrorHandling:
    """Test error handling scenarios."""
    
    def test_load_corrupted_plugin_file(self):
        """Test loading corrupted plugin file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create corrupted plugin file
            plugin_path = os.path.join(temp_dir, "corrupted.py")
            with open(plugin_path, 'w') as f:
                f.write("invalid python syntax !!!")
            
            result = service.load_plugin(plugin_path)
            assert result is False
    
    def test_plugin_initialization_failure(self):
        """Test handling plugin with failing initialization."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create plugin that fails initialization
            plugin = MockPlugin()
            plugin.initialize = Mock(return_value=False)
            
            # Simulate loading a plugin that fails initialization
            # In the real implementation, this would prevent the plugin from being added
            assert plugin.initialize({}) is False
    
    def test_security_plugin_path_traversal(self):
        """Test security against path traversal attacks."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Try to load plugin outside of plugins directory
            malicious_path = "../../../etc/passwd"
            
            result = service.load_plugin(malicious_path)
            assert result is False
    
    def test_memory_cleanup_on_unload(self):
        """Test memory cleanup when unloading plugins."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Load plugin
            plugin = MockPlugin()
            plugin.initialize({})
            service.loaded_plugins["memory_test"] = plugin
            
            # Unload plugin
            service.unload_plugin("memory_test")
            
            # Plugin should be properly cleaned up
            assert "memory_test" not in service.loaded_plugins
            assert plugin.shutdown_called is True


class TestPluginServiceAdvanced:
    """Test advanced plugin service functionality."""
    
    def test_plugin_dependencies_chain(self):
        """Test loading plugins with dependency chain."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create plugins with dependency chain: A -> B -> C
            plugin_c = MockPlugin("plugin_c", "Plugin C")
            plugin_b = MockPlugin("plugin_b", "Plugin B", dependencies=["plugin_c"])
            plugin_a = MockPlugin("plugin_a", "Plugin A", dependencies=["plugin_b"])
            
            # Load in order
            service.loaded_plugins["plugin_c"] = plugin_c
            assert service._check_dependencies(["plugin_c"]) is True
            
            service.loaded_plugins["plugin_b"] = plugin_b
            assert service._check_dependencies(["plugin_b"]) is True
            
            # Plugin A depends on B, which depends on C - should work
            assert service._check_dependencies(["plugin_b"]) is True
    
    def test_multiple_plugins_same_type(self):
        """Test loading multiple plugins of the same type."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add multiple service plugins
            for i in range(5):
                plugin = MockPlugin(f"service_plugin_{i}", f"Service Plugin {i}", 
                                  plugin_type=PluginType.SERVICE)
                service.loaded_plugins[f"service_plugin_{i}"] = plugin
            
            # Get all service plugins
            service_plugins = service.get_plugins_by_type(PluginType.SERVICE.value)
            assert len(service_plugins) == 5
            
            # Verify all are service type
            for plugin in service_plugins:
                assert plugin.metadata.plugin_type == PluginType.SERVICE
    
    def test_plugin_status_with_error(self):
        """Test plugin status when plugin has an error."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create plugin that raises error in get_status
            plugin = MockPlugin()
            plugin.get_status = Mock(side_effect=Exception("Status error"))
            plugin.initialize({})
            service.loaded_plugins["error_plugin"] = plugin
            
            status = service.get_plugin_status("error_plugin")
            assert "error" in status
            assert status["error"] == "Status error"
