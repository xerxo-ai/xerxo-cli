"""
Tests for gateway server module
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock, AsyncMock

from xerxo.gateway.server import create_app, GatewayState, MessageRequest
from xerxo.config import XerxoConfig


class TestGatewayApp:
    """Tests for gateway FastAPI application"""
    
    @pytest.fixture
    def app(self, sample_config):
        """Create test app"""
        return create_app(sample_config)
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return TestClient(app)
    
    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Xerxo Gateway"
        assert data["status"] == "running"
    
    def test_health_endpoint(self, client):
        """Test health endpoint"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_channels_endpoint(self, client):
        """Test channels list endpoint"""
        response = client.get("/api/channels")
        
        assert response.status_code == 200
        data = response.json()
        assert "channels" in data
    
    def test_sessions_endpoint(self, client):
        """Test sessions list endpoint"""
        response = client.get("/api/sessions")
        
        assert response.status_code == 200
        data = response.json()
        assert "sessions" in data


class TestGatewayState:
    """Tests for GatewayState class"""
    
    def test_state_init(self):
        """Test state initialization"""
        state = GatewayState()
        
        assert len(state.connections) == 0
        assert len(state.channel_handlers) == 0
        assert len(state.sessions) == 0
    
    @pytest.mark.asyncio
    async def test_broadcast_no_connections(self):
        """Test broadcast with no connections"""
        state = GatewayState()
        
        # Should not raise
        await state.broadcast("test_event", {"data": "test"})


class TestMessageRequest:
    """Tests for MessageRequest model"""
    
    def test_valid_request(self):
        """Test valid message request"""
        request = MessageRequest(
            channel="whatsapp",
            sender_id="user123",
            message="Hello!"
        )
        
        assert request.channel == "whatsapp"
        assert request.sender_id == "user123"
        assert request.message == "Hello!"
        assert request.metadata == {}
    
    def test_request_with_metadata(self):
        """Test request with metadata"""
        request = MessageRequest(
            channel="telegram",
            sender_id="user456",
            message="Test",
            metadata={"chat_id": "12345"}
        )
        
        assert request.metadata["chat_id"] == "12345"
