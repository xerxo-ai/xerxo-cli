"""
Tests for configuration module
"""

import pytest
import yaml
from pathlib import Path

from xerxo.config import (
    XerxoConfig,
    GatewayConfig,
    AgentConfig,
    get_config,
    save_config,
    get_value,
    set_value,
    get_config_dir,
)


class TestXerxoConfig:
    """Tests for XerxoConfig model"""
    
    def test_default_config(self):
        """Test default configuration values"""
        config = XerxoConfig()
        
        assert config.api_url == "https://api.xerxo.ai"
        assert config.api_key is None
        assert config.default_agent == "main"
        assert config.output_format == "rich"
        assert config.theme == "dark"
    
    def test_config_with_values(self, sample_config):
        """Test configuration with custom values"""
        assert sample_config.api_url == "https://api.test.xerxo.ai"
        assert sample_config.api_key == "test_api_key_123"
        assert sample_config.gateway.port == 8080
        assert sample_config.agent.default_model == "gpt-4o"
    
    def test_config_serialization(self, sample_config):
        """Test config can be serialized to dict"""
        data = sample_config.model_dump()
        
        assert isinstance(data, dict)
        assert data["api_url"] == "https://api.test.xerxo.ai"
        assert data["gateway"]["port"] == 8080
    
    def test_config_from_dict(self):
        """Test creating config from dict"""
        data = {
            "api_url": "https://custom.api.com",
            "api_key": "custom_key",
            "gateway": {"port": 9000}
        }
        
        config = XerxoConfig(**data)
        assert config.api_url == "https://custom.api.com"
        assert config.gateway.port == 9000


class TestGatewayConfig:
    """Tests for GatewayConfig model"""
    
    def test_default_gateway_config(self):
        """Test default gateway configuration"""
        config = GatewayConfig()
        
        assert config.port == 8080
        assert config.bind == "localhost"
        assert config.token is None
        assert config.auto_start is False
    
    def test_custom_gateway_config(self):
        """Test custom gateway configuration"""
        config = GatewayConfig(port=9090, bind="0.0.0.0", auto_start=True)
        
        assert config.port == 9090
        assert config.bind == "0.0.0.0"
        assert config.auto_start is True


class TestAgentConfig:
    """Tests for AgentConfig model"""
    
    def test_default_agent_config(self):
        """Test default agent configuration"""
        config = AgentConfig()
        
        assert config.default_model == "gpt-4o"
        assert config.default_provider == "openai"
        assert config.max_steps == 10
        assert config.temperature == 0.7
        assert config.timeout == 120
    
    def test_custom_agent_config(self):
        """Test custom agent configuration"""
        config = AgentConfig(
            default_model="claude-3",
            default_provider="anthropic",
            max_steps=20,
            temperature=0.5
        )
        
        assert config.default_model == "claude-3"
        assert config.default_provider == "anthropic"
        assert config.max_steps == 20


class TestConfigFileOperations:
    """Tests for config file operations"""
    
    def test_save_and_load_config(self, tmp_path, sample_config, monkeypatch):
        """Test saving and loading config from file"""
        config_file = tmp_path / "config.yaml"
        
        # Patch the config path
        monkeypatch.setattr("xerxo.config.get_config_path", lambda: config_file)
        monkeypatch.setattr("xerxo.config.get_config_dir", lambda: tmp_path)
        
        # Save config
        save_config(sample_config)
        
        # Verify file exists
        assert config_file.exists()
        
        # Load and verify
        loaded = get_config()
        assert loaded.api_url == sample_config.api_url
        assert loaded.api_key == sample_config.api_key
    
    def test_get_value_simple(self, sample_config):
        """Test getting simple config values"""
        assert get_value("api_url", sample_config) == "https://api.test.xerxo.ai"
        assert get_value("default_agent", sample_config) == "main"
    
    def test_get_value_nested(self, sample_config):
        """Test getting nested config values"""
        assert get_value("gateway.port", sample_config) == 8080
        assert get_value("agent.default_model", sample_config) == "gpt-4o"
    
    def test_get_value_nonexistent(self, sample_config):
        """Test getting non-existent config value"""
        assert get_value("nonexistent.key", sample_config) is None
    
    def test_set_value(self, tmp_path, monkeypatch):
        """Test setting config values"""
        config_file = tmp_path / "config.yaml"
        
        monkeypatch.setattr("xerxo.config.get_config_path", lambda: config_file)
        monkeypatch.setattr("xerxo.config.get_config_dir", lambda: tmp_path)
        
        # Set value
        new_config = set_value("api_url", "https://new.api.com")
        
        assert new_config.api_url == "https://new.api.com"
        
        # Verify persisted
        loaded = get_config()
        assert loaded.api_url == "https://new.api.com"


class TestEnvironmentVariables:
    """Tests for environment variable overrides"""
    
    def test_env_override_api_url(self, tmp_path, monkeypatch):
        """Test API URL can be overridden by env var"""
        config_file = tmp_path / "config.yaml"
        
        # Create config file
        with open(config_file, "w") as f:
            yaml.dump({"api_url": "https://file.api.com"}, f)
        
        monkeypatch.setattr("xerxo.config.get_config_path", lambda: config_file)
        monkeypatch.setenv("XERXO_API_URL", "https://env.api.com")
        
        config = get_config()
        assert config.api_url == "https://env.api.com"
    
    def test_env_override_api_key(self, tmp_path, monkeypatch):
        """Test API key can be overridden by env var"""
        config_file = tmp_path / "config.yaml"
        
        with open(config_file, "w") as f:
            yaml.dump({"api_key": "file_key"}, f)
        
        monkeypatch.setattr("xerxo.config.get_config_path", lambda: config_file)
        monkeypatch.setenv("XERXO_API_KEY", "env_key")
        
        config = get_config()
        assert config.api_key == "env_key"
