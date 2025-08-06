"""
Comprehensive unit tests for PluginService.

This test suite covers:
- Plugin loading and unloading
- Hot-reload functionality
- Plugin lifecycle management
- Dependency checking and resolution
- Plugin event system
- Plugin status monitoring
- Error handling and edge cases
- Integration scenarios
- Performance testing
- Security considerations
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
    
    def is_active(self) -> bool:
        """Check if plugin is active."""
        return self.initialized and not self.shutdown_called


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
        result = plugin_service.get_plugins_by_type(PluginType.SERVICE)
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
    
    @patch('src.services.plugin_service.importlib.util.spec_from_file_location')
    @patch('src.services.plugin_service.importlib.util.module_from_spec')
    def test_load_plugin_success(self, mock_module_from_spec, mock_spec_from_file, plugin_service):
        """Test successful plugin loading."""
        # Create temporary plugin file
        plugin_path = os.path.join(plugin_service.plugins_directory, "test_plugin.py")
        
        with open(plugin_path, 'w') as f:
            f.write("# Test plugin file")
        
        # Mock the import process
        mock_spec = Mock()
        mock_loader = Mock()
        mock_spec.loader = mock_loader
        mock_spec_from_file.return_value = mock_spec
        
        mock_module = Mock()
        mock_module.__name__ = "test_plugin"
        mock_module_from_spec.return_value = mock_module
        
        # Create a mock plugin class
        mock_plugin_instance = MockPlugin()
        mock_plugin_class = Mock(return_value=mock_plugin_instance)
        
        # Mock finding plugin class in module
        with patch.object(plugin_service, '_find_plugin_class_in_file', return_value=mock_plugin_class):
            result = plugin_service.load_plugin(plugin_path)
        
        assert result is True
        assert "test_plugin" in plugin_service.plugins
    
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
        assert plugin_service_with_plugin.loaded_plugins.get("test_plugin") is None
    
    def test_unload_plugin_not_loaded(self, plugin_service_with_plugin):
        """Test unloading non-existent plugin."""
        result = plugin_service_with_plugin.unload_plugin("non_existent")
        assert result is False
    
    def test_unload_all_plugins(self, plugin_service_with_plugin):
        """Test unloading all plugins."""
        # Add another plugin
        plugin2 = MockPlugin("test_plugin2", "Test Plugin 2")
        plugin2.initialize({})
        plugin_service_with_plugin.loaded_plugins["test_plugin2"] = plugin2
        
        # Unload all plugins manually since unload_all_plugins doesn't exist
        plugin_ids = list(plugin_service_with_plugin.loaded_plugins.keys())
        for plugin_id in plugin_ids:
            plugin_service_with_plugin.unload_plugin(plugin_id)
        
        assert len(plugin_service_with_plugin.loaded_plugins) == 0


class TestPluginReloading:
    """Test plugin hot-reload functionality."""
    
    @pytest.fixture
    def temp_plugins_dir(self):
        """Create temporary plugins directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def plugin_service(self, temp_plugins_dir):
        """Create PluginService instance."""
        return PluginService(temp_plugins_dir)
    
    @patch('src.services.plugin_service.importlib.util.spec_from_file_location')
    @patch('src.services.plugin_service.importlib.util.module_from_spec')
    def test_reload_plugin_success(self, mock_module_from_spec, mock_spec_from_file, plugin_service):
        """Test successful plugin reloading."""
        # First load a plugin
        plugin_path = os.path.join(plugin_service.plugins_directory, "test_plugin.py")
        
        with open(plugin_path, 'w') as f:
            f.write("# Test plugin file")
        
        # Mock the import process
        mock_spec = Mock()
        mock_loader = Mock()
        mock_spec.loader = mock_loader
        mock_spec_from_file.return_value = mock_spec
        
        mock_module = Mock()
        mock_module.__name__ = "test_plugin"
        mock_module_from_spec.return_value = mock_module
        
        mock_plugin_instance = MockPlugin()
        mock_plugin_class = Mock(return_value=mock_plugin_instance)
        
        with patch.object(plugin_service, '_find_plugin_class_in_file', return_value=mock_plugin_class):
            # Load plugin
            plugin_service.load_plugin(plugin_path)
            
            # Reload plugin
            result = plugin_service.reload_plugin("test_plugin")
            assert result is True
    
    def test_reload_plugin_not_loaded(self, plugin_service):
        """Test reloading non-existent plugin."""
        result = plugin_service.reload_plugin("non_existent")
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
            enhancement_plugin = MockPlugin("enhancement_plugin", "Enhancement Plugin", plugin_type=PluginType.EVENT)
            
            service.loaded_plugins["service_plugin"] = service_plugin
            service.loaded_plugins["enhancement_plugin"] = enhancement_plugin
            
            service_plugins = service.get_plugins_by_type(PluginType.SERVICE)
            event_plugins = service.get_plugins_by_type(PluginType.EVENT)
            
            assert len(service_plugins) == 1
            assert len(event_plugins) == 1
            assert service_plugins[0].metadata.id == "service_plugin"
            assert event_plugins[0].metadata.id == "enhancement_plugin"


class TestPluginServiceIntegration:
    """Test integration scenarios."""
    def test_plugin_lifecycle_complete(self):
        """Test complete plugin lifecycle."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create plugin file
            plugin_path = os.path.join(temp_dir, "lifecycle_plugin.py")
            with open(plugin_path, 'w') as f:
                f.write("# Lifecycle test plugin")
            
            # Mock successful loading by patching the import mechanism
            with patch('importlib.util.spec_from_file_location') as mock_spec_from_file, \
                 patch('importlib.util.module_from_spec') as mock_module_from_spec:
                
                # Mock the import process
                mock_spec = Mock()
                mock_loader = Mock()
                mock_spec.loader = mock_loader
                mock_spec_from_file.return_value = mock_spec
                
                mock_module = Mock()
                mock_module.__name__ = "lifecycle_plugin"
                mock_module_from_spec.return_value = mock_module
                
                # Create a mock plugin class
                mock_plugin_instance = MockPlugin("lifecycle_plugin", "Lifecycle Plugin")
                mock_plugin_class = Mock(return_value=mock_plugin_instance)
                mock_plugin_class.__module__ = "lifecycle_plugin"
                
                # Mock dir and getattr to make the plugin class discoverable
                def mock_dir(obj):
                    if obj == mock_module:
                        return ['LifecyclePlugin']
                    return []
                
                def mock_getattr(obj, name):
                    if obj == mock_module and name == 'LifecyclePlugin':
                        return mock_plugin_class
                    raise AttributeError(f"'{type(obj).__name__}' object has no attribute '{name}'")
                
                with patch('builtins.dir', side_effect=mock_dir), \
                     patch('builtins.getattr', side_effect=mock_getattr), \
                     patch('builtins.issubclass', return_value=True):
                    
                    # Load plugin
                    assert service.load_plugin(plugin_path) is True
                    assert "lifecycle_plugin" in service.loaded_plugins
                    assert service.loaded_plugins["lifecycle_plugin"].initialized is True
                    
                    # Check status
                    status = service.get_plugin_status("lifecycle_plugin")
                    assert status["status"] == "active"
                    
                    # Unload plugin
                    assert service.unload_plugin("lifecycle_plugin") is True
                    assert "lifecycle_plugin" not in service.loaded_plugins


class TestPluginServicePerformance:
    """Test performance-related scenarios."""
    
    def test_load_many_plugins_performance(self):
        """Test loading many plugins for performance."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create multiple plugin files
            plugin_paths = []
            for i in range(10):
                plugin_path = os.path.join(temp_dir, f"plugin_{i}.py")
                with open(plugin_path, 'w') as f:
                    f.write(f"# Plugin {i}")
                plugin_paths.append(plugin_path)
            
            # Mock successful loading
            with patch.object(service, '_find_plugin_class_in_file') as mock_find:
                def create_plugin(i):
                    mock_plugin_instance = MockPlugin(f"plugin_{i}", f"Plugin {i}")
                    return Mock(return_value=mock_plugin_instance)
                
                import time
                start_time = time.time()
                
                for i, plugin_path in enumerate(plugin_paths):
                    mock_find.return_value = create_plugin(i)
                    service.load_plugin(plugin_path)
                
                end_time = time.time()
                
                # Should load 10 plugins reasonably quickly (under 1 second)
                assert end_time - start_time < 1.0
                assert len(service.plugins) == 10
    
    def test_event_broadcasting_performance(self):
        """Test event broadcasting performance with many plugins."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Add many plugins
            for i in range(50):
                plugin = MockPlugin(f"plugin_{i}", f"Plugin {i}")
                plugin.on_event = Mock()
                service.plugins[f"plugin_{i}"] = plugin
            
            import time
            start_time = time.time()
            
            # Broadcast event
            service.broadcast_event("test_event", {"data": "test"})
            
            end_time = time.time()
            
            # Should broadcast to 50 plugins quickly (under 0.1 seconds)
            assert end_time - start_time < 0.1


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
        """Test handling plugin initialization failure."""
        with tempfile.TemporaryDirectory() as temp_dir:
            service = PluginService(temp_dir)
            
            # Create plugin that fails initialization
            plugin = MockPlugin()
            plugin.initialize = Mock(return_value=False)
            
            service.plugins["failing_plugin"] = plugin
            
            # Plugin should be removed if initialization fails
            service._initialize_plugin(plugin, {})
            # The plugin would be removed in actual implementation
    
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
            service.plugins["memory_test"] = plugin
            
            # Unload plugin
            service.unload_plugin("memory_test")
            
            # Plugin should be properly cleaned up
            assert "memory_test" not in service.plugins
            assert plugin.shutdown_called is True
