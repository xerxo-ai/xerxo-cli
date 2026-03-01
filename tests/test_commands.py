"""
Tests for CLI commands
"""

import pytest
from click.testing import CliRunner
from unittest.mock import patch, MagicMock, AsyncMock

from xerxo.cli import cli


class TestCLIRoot:
    """Tests for root CLI command"""
    
    def test_help(self, cli_runner):
        """Test --help flag"""
        result = cli_runner.invoke(cli, ["--help"])
        
        assert result.exit_code == 0
        assert "Xerxo CLI" in result.output
        assert "agent" in result.output
        assert "workflow" in result.output
    
    def test_version(self, cli_runner):
        """Test --version flag"""
        result = cli_runner.invoke(cli, ["--version"])
        
        assert result.exit_code == 0
        assert "1.0.0" in result.output


class TestAgentCommands:
    """Tests for agent commands"""
    
    def test_agent_help(self, cli_runner):
        """Test agent --help"""
        result = cli_runner.invoke(cli, ["agent", "--help"])
        
        assert result.exit_code == 0
        assert "chat" in result.output
        assert "ask" in result.output
        assert "list" in result.output
    
    @patch("xerxo.commands.agent.XerxoClient")
    def test_agent_list(self, mock_client_class, cli_runner, mock_client, sample_config):
        """Test agent list command"""
        # Setup mock
        mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_class.return_value.__aexit__ = AsyncMock()
        
        with patch("xerxo.config.get_config", return_value=sample_config):
            result = cli_runner.invoke(cli, ["agent", "list"])
        
        assert result.exit_code == 0
    
    @patch("xerxo.commands.agent.XerxoClient")
    def test_agent_tools(self, mock_client_class, cli_runner, mock_client, sample_config):
        """Test agent tools command"""
        mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_class.return_value.__aexit__ = AsyncMock()
        
        with patch("xerxo.config.get_config", return_value=sample_config):
            result = cli_runner.invoke(cli, ["agent", "tools"])
        
        assert result.exit_code == 0


class TestWorkflowCommands:
    """Tests for workflow commands"""
    
    def test_workflow_help(self, cli_runner):
        """Test workflow --help"""
        result = cli_runner.invoke(cli, ["workflow", "--help"])
        
        assert result.exit_code == 0
        assert "list" in result.output
        assert "run" in result.output
        assert "status" in result.output
    
    @patch("xerxo.commands.workflow.XerxoClient")
    def test_workflow_list(self, mock_client_class, cli_runner, mock_client, sample_config):
        """Test workflow list command"""
        mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_class.return_value.__aexit__ = AsyncMock()
        
        with patch("xerxo.config.get_config", return_value=sample_config):
            result = cli_runner.invoke(cli, ["workflow", "list"])
        
        assert result.exit_code == 0


class TestSkillCommands:
    """Tests for skill commands"""
    
    def test_skill_help(self, cli_runner):
        """Test skill --help"""
        result = cli_runner.invoke(cli, ["skill", "--help"])
        
        assert result.exit_code == 0
        assert "list" in result.output
        assert "run" in result.output
        assert "marketplace" in result.output
    
    def test_marketplace_help(self, cli_runner):
        """Test skill marketplace --help"""
        result = cli_runner.invoke(cli, ["skill", "marketplace", "--help"])
        
        assert result.exit_code == 0
        assert "browse" in result.output
        assert "install" in result.output


class TestTaskCommands:
    """Tests for task commands"""
    
    def test_task_help(self, cli_runner):
        """Test task --help"""
        result = cli_runner.invoke(cli, ["task", "--help"])
        
        assert result.exit_code == 0
        assert "list" in result.output
        assert "add" in result.output
        assert "complete" in result.output
    
    @patch("xerxo.commands.task.XerxoClient")
    def test_task_list(self, mock_client_class, cli_runner, mock_client, sample_config):
        """Test task list command"""
        mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_class.return_value.__aexit__ = AsyncMock()
        
        with patch("xerxo.config.get_config", return_value=sample_config):
            result = cli_runner.invoke(cli, ["task", "list"])
        
        assert result.exit_code == 0


class TestChannelCommands:
    """Tests for channel commands"""
    
    def test_channel_help(self, cli_runner):
        """Test channel --help"""
        result = cli_runner.invoke(cli, ["channel", "--help"])
        
        assert result.exit_code == 0
        assert "list" in result.output
        assert "status" in result.output
        assert "connect" in result.output


class TestGatewayCommands:
    """Tests for gateway commands"""
    
    def test_gateway_help(self, cli_runner):
        """Test gateway --help"""
        result = cli_runner.invoke(cli, ["gateway", "--help"])
        
        assert result.exit_code == 0
        assert "start" in result.output
        assert "stop" in result.output
        assert "status" in result.output


class TestBrowserCommands:
    """Tests for browser commands"""
    
    def test_browser_help(self, cli_runner):
        """Test browser --help"""
        result = cli_runner.invoke(cli, ["browser", "--help"])
        
        assert result.exit_code == 0
        assert "start" in result.output
        assert "navigate" in result.output
        assert "screenshot" in result.output


class TestConfigCommands:
    """Tests for config commands"""
    
    def test_config_help(self, cli_runner):
        """Test config --help"""
        result = cli_runner.invoke(cli, ["config", "--help"])
        
        assert result.exit_code == 0
        assert "set" in result.output
        assert "get" in result.output
        assert "list" in result.output
    
    def test_config_list(self, cli_runner, sample_config):
        """Test config list command"""
        with patch("xerxo.config.get_config", return_value=sample_config):
            result = cli_runner.invoke(cli, ["config", "list"])
        
        assert result.exit_code == 0
        assert "api_url" in result.output


class TestAuthCommands:
    """Tests for auth commands"""
    
    def test_auth_help(self, cli_runner):
        """Test auth --help"""
        result = cli_runner.invoke(cli, ["auth", "--help"])
        
        assert result.exit_code == 0
        assert "login" in result.output
        assert "logout" in result.output
        assert "status" in result.output
    
    def test_auth_status_not_authenticated(self, cli_runner, sample_config):
        """Test auth status when not authenticated"""
        config = sample_config
        config.api_key = None
        
        with patch("xerxo.config.get_config", return_value=config):
            result = cli_runner.invoke(cli, ["auth", "status"])
        
        assert result.exit_code == 0
        assert "Not authenticated" in result.output


class TestDoctorCommand:
    """Tests for doctor command"""
    
    def test_doctor(self, cli_runner):
        """Test doctor command"""
        result = cli_runner.invoke(cli, ["doctor"])
        
        assert result.exit_code == 0
        assert "Health Check" in result.output
        assert "Python Version" in result.output
