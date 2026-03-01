"""
Tests for API client module
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import httpx

from xerxo.client import XerxoClient, AgentRunResponse


class TestXerxoClient:
    """Tests for XerxoClient"""
    
    def test_client_init_defaults(self):
        """Test client initialization with defaults"""
        client = XerxoClient()
        
        assert client.api_url == "https://api.xerxo.ai"
        assert client.api_key is None
        assert client.timeout == 120.0
    
    def test_client_init_custom(self):
        """Test client initialization with custom values"""
        client = XerxoClient(
            api_url="https://custom.api.com",
            api_key="custom_key",
            timeout=60.0
        )
        
        assert client.api_url == "https://custom.api.com"
        assert client.api_key == "custom_key"
        assert client.timeout == 60.0
    
    def test_url_building(self):
        """Test URL construction"""
        client = XerxoClient(api_url="https://api.example.com")
        
        assert client._url("/api/test") == "https://api.example.com/api/test"
        assert client._url("api/test") == "https://api.example.com/api/test"
    
    def test_headers_without_auth(self):
        """Test headers without API key"""
        client = XerxoClient()
        headers = client._get_headers()
        
        assert headers["Content-Type"] == "application/json"
        assert "Authorization" not in headers
    
    def test_headers_with_auth(self):
        """Test headers with API key"""
        client = XerxoClient(api_key="test_key")
        headers = client._get_headers()
        
        assert headers["Content-Type"] == "application/json"
        assert headers["Authorization"] == "Bearer test_key"


class TestAgentRunResponse:
    """Tests for AgentRunResponse model"""
    
    def test_success_response(self):
        """Test successful response parsing"""
        response = AgentRunResponse(
            success=True,
            response="Hello!",
            run_id="run_123",
            tool_calls=[{"name": "search"}],
            session_id="session_123"
        )
        
        assert response.success is True
        assert response.response == "Hello!"
        assert response.run_id == "run_123"
        assert len(response.tool_calls) == 1
    
    def test_error_response(self):
        """Test error response parsing"""
        response = AgentRunResponse(
            success=False,
            error="Something went wrong"
        )
        
        assert response.success is False
        assert response.error == "Something went wrong"
        assert response.response is None
    
    def test_minimal_response(self):
        """Test minimal response with defaults"""
        response = AgentRunResponse(success=True)
        
        assert response.success is True
        assert response.response is None
        assert response.tool_calls == []
        assert response.artifacts == []


class TestClientMethods:
    """Tests for client API methods"""
    
    @pytest.mark.asyncio
    async def test_agent_run(self, mock_client):
        """Test agent run method"""
        response = await mock_client.agent_run(
            message="Hello",
            user_id="test_user"
        )
        
        assert response.success is True
        assert response.response == "Test response from agent"
        mock_client.agent_run.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_agent_list(self, mock_client):
        """Test agent list method"""
        agents = await mock_client.agent_list()
        
        assert len(agents) == 1
        assert agents[0]["name"] == "Test Agent"
    
    @pytest.mark.asyncio
    async def test_workflow_list(self, mock_client):
        """Test workflow list method"""
        workflows = await mock_client.workflow_list()
        
        assert len(workflows) == 1
        assert workflows[0]["name"] == "Test Workflow"
    
    @pytest.mark.asyncio
    async def test_workflow_run(self, mock_client):
        """Test workflow run method"""
        result = await mock_client.workflow_run("wf_1")
        
        assert result["success"] is True
        assert result["steps_succeeded"] == 3
    
    @pytest.mark.asyncio
    async def test_skill_list(self, mock_client):
        """Test skill list method"""
        skills = await mock_client.skill_list()
        
        assert len(skills) == 1
        assert skills[0]["name"] == "Test Skill"
    
    @pytest.mark.asyncio
    async def test_marketplace_browse(self, mock_client):
        """Test marketplace browse method"""
        result = await mock_client.marketplace_browse()
        
        assert len(result["skills"]) == 1
        assert result["skills"][0]["name"] == "Market Skill"
    
    @pytest.mark.asyncio
    async def test_task_list(self, mock_client):
        """Test task list method"""
        tasks = await mock_client.task_list()
        
        assert len(tasks) == 1
        assert tasks[0]["title"] == "Test Task"
    
    @pytest.mark.asyncio
    async def test_task_create(self, mock_client):
        """Test task create method"""
        result = await mock_client.task_create("New Task")
        
        assert result["success"] is True
        assert result["task"]["title"] == "New Task"
    
    @pytest.mark.asyncio
    async def test_channel_list(self, mock_client):
        """Test channel list method"""
        channels = await mock_client.channel_list()
        
        assert len(channels) == 1
        assert channels[0]["type"] == "whatsapp"
    
    @pytest.mark.asyncio
    async def test_login(self, mock_client):
        """Test login method"""
        result = await mock_client.login("user", "pass")
        
        assert result["access_token"] == "new_token_123"
    
    @pytest.mark.asyncio
    async def test_whoami(self, mock_client):
        """Test whoami method"""
        result = await mock_client.whoami()
        
        assert result["username"] == "testuser"
