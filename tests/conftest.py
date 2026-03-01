"""
Pytest configuration and fixtures for Xerxo CLI tests
"""

import pytest
import asyncio
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from xerxo.config import XerxoConfig, GatewayConfig, AgentConfig


@pytest.fixture
def temp_config_dir(tmp_path):
    """Create a temporary config directory"""
    config_dir = tmp_path / ".xerxo"
    config_dir.mkdir()
    return config_dir


@pytest.fixture
def sample_config():
    """Create a sample configuration"""
    return XerxoConfig(
        api_url="https://api.test.xerxo.ai",
        api_key="test_api_key_123",
        default_agent="main",
        output_format="rich",
        theme="dark",
        gateway=GatewayConfig(port=8080, bind="localhost"),
        agent=AgentConfig(default_model="gpt-4o", max_steps=10)
    )


@pytest.fixture
def mock_client():
    """Create a mock XerxoClient"""
    client = AsyncMock()
    
    # Mock agent responses
    client.agent_run = AsyncMock(return_value=MagicMock(
        success=True,
        response="Test response from agent",
        run_id="run_123",
        tool_calls=[],
        artifacts=[],
        session_id="session_123"
    ))
    
    client.agent_list = AsyncMock(return_value=[
        {"id": "agent_1", "name": "Test Agent", "model": "gpt-4o", "status": "active"}
    ])
    
    client.agent_tools = AsyncMock(return_value=[
        {"name": "search_data", "description": "Search data", "risk_level": "low", "requires_approval": False}
    ])
    
    client.agent_config = AsyncMock(return_value={
        "id": "main",
        "name": "Xerxo Agent",
        "model": "gpt-4o",
        "provider": "openai",
        "max_steps": 10
    })
    
    # Mock workflow responses
    client.workflow_list = AsyncMock(return_value=[
        {"id": "wf_1", "name": "Test Workflow", "steps": [], "enabled": True}
    ])
    
    client.workflow_run = AsyncMock(return_value={
        "success": True,
        "run_id": "run_wf_123",
        "steps_succeeded": 3,
        "steps_failed": 0
    })
    
    # Mock skill responses
    client.skill_list = AsyncMock(return_value=[
        {"id": "skill_1", "name": "Test Skill", "trigger": "manual", "enabled": True}
    ])
    
    client.marketplace_browse = AsyncMock(return_value={
        "skills": [
            {"id": "mkt_1", "name": "Market Skill", "category": "productivity", "installs": 100, "rating": 4.5}
        ],
        "total": 1
    })
    
    # Mock task responses
    client.task_list = AsyncMock(return_value=[
        {"id": "task_1", "title": "Test Task", "priority": "medium", "status": "pending"}
    ])
    
    client.task_create = AsyncMock(return_value={
        "success": True,
        "task": {"id": "task_new", "title": "New Task"}
    })
    
    # Mock channel responses
    client.channel_list = AsyncMock(return_value=[
        {"id": "ch_1", "type": "whatsapp", "name": "+1234567890", "status": "connected"}
    ])
    
    client.channel_health = AsyncMock(return_value={
        "connections": [
            {"id": "ch_1", "type": "whatsapp", "status": "connected", "last_ping": "2024-01-01T00:00:00Z"}
        ]
    })
    
    # Mock auth responses
    client.login = AsyncMock(return_value={
        "access_token": "new_token_123",
        "token_type": "bearer"
    })
    
    client.whoami = AsyncMock(return_value={
        "username": "testuser",
        "roles": ["user"],
        "workspace_type": "business"
    })
    
    # Mock gateway responses
    client.gateway_health = AsyncMock(return_value={
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"
    })
    
    return client


@pytest.fixture
def cli_runner():
    """Create a Click CLI test runner"""
    from click.testing import CliRunner
    return CliRunner()


@pytest.fixture
def event_loop():
    """Create an event loop for async tests"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# Helper to run async functions in tests
def run_async(coro):
    """Run an async coroutine synchronously"""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()
