"""
Tests for sandbox execution module
"""

import pytest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock

from xerxo.sandbox.executor import (
    SandboxExecutor,
    SubprocessSandbox,
    DockerSandbox,
    ExecutionResult,
    create_sandbox,
)


class TestExecutionResult:
    """Tests for ExecutionResult dataclass"""
    
    def test_success_result(self):
        """Test successful execution result"""
        result = ExecutionResult(
            success=True,
            stdout="Hello World",
            exit_code=0,
            duration_ms=100
        )
        
        assert result.success is True
        assert result.stdout == "Hello World"
        assert result.stderr == ""
        assert result.exit_code == 0
    
    def test_error_result(self):
        """Test error execution result"""
        result = ExecutionResult(
            success=False,
            stderr="Error occurred",
            exit_code=1,
            error="Execution failed"
        )
        
        assert result.success is False
        assert result.error == "Execution failed"
        assert result.exit_code == 1


class TestSubprocessSandbox:
    """Tests for SubprocessSandbox"""
    
    def test_sandbox_init(self, tmp_path):
        """Test sandbox initialization"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        assert sandbox.work_dir.exists()
    
    @pytest.mark.asyncio
    async def test_python_execution(self, tmp_path):
        """Test Python code execution"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        result = await sandbox.execute(
            code='print("Hello from Python")',
            language="python",
            timeout=10
        )
        
        assert result.success is True
        assert "Hello from Python" in result.stdout
        assert result.exit_code == 0
    
    @pytest.mark.asyncio
    async def test_bash_execution(self, tmp_path):
        """Test Bash code execution"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        result = await sandbox.execute(
            code='echo "Hello from Bash"',
            language="bash",
            timeout=10
        )
        
        assert result.success is True
        assert "Hello from Bash" in result.stdout
    
    @pytest.mark.asyncio
    async def test_execution_error(self, tmp_path):
        """Test execution with error"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        result = await sandbox.execute(
            code='import nonexistent_module',
            language="python",
            timeout=10
        )
        
        assert result.success is False
        assert result.exit_code != 0
    
    @pytest.mark.asyncio
    async def test_unsupported_language(self, tmp_path):
        """Test unsupported language"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        result = await sandbox.execute(
            code='console.log("test")',
            language="unknown",
            timeout=10
        )
        
        assert result.success is False
        assert "Unsupported language" in result.error
    
    @pytest.mark.asyncio
    async def test_timeout(self, tmp_path):
        """Test execution timeout"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        
        result = await sandbox.execute(
            code='import time; time.sleep(10)',
            language="python",
            timeout=1
        )
        
        assert result.success is False
        assert "timed out" in result.error.lower()
    
    @pytest.mark.asyncio
    async def test_cleanup(self, tmp_path):
        """Test sandbox cleanup"""
        sandbox = SubprocessSandbox(work_dir=str(tmp_path / "sandbox"))
        work_dir = sandbox.work_dir
        
        assert work_dir.exists()
        
        await sandbox.cleanup()
        
        assert not work_dir.exists()


class TestDockerSandbox:
    """Tests for DockerSandbox"""
    
    def test_sandbox_init(self):
        """Test Docker sandbox initialization"""
        sandbox = DockerSandbox(
            image="python:3.11-slim",
            memory_limit="128m",
            cpu_limit=0.5
        )
        
        assert sandbox.image == "python:3.11-slim"
        assert sandbox.memory_limit == "128m"
        assert sandbox.cpu_limit == 0.5
        assert sandbox.network_disabled is True
    
    def test_sandbox_init_defaults(self):
        """Test Docker sandbox default values"""
        sandbox = DockerSandbox()
        
        assert sandbox.image == "python:3.11-slim"
        assert sandbox.memory_limit == "256m"
        assert sandbox.cpu_limit == 1.0


class TestSandboxFactory:
    """Tests for sandbox factory function"""
    
    @pytest.mark.asyncio
    async def test_create_subprocess_sandbox(self):
        """Test creating subprocess sandbox"""
        sandbox = await create_sandbox(mode="subprocess")
        
        assert isinstance(sandbox, SubprocessSandbox)
    
    @pytest.mark.asyncio
    async def test_create_docker_sandbox(self):
        """Test creating docker sandbox"""
        sandbox = await create_sandbox(mode="docker")
        
        assert isinstance(sandbox, DockerSandbox)
    
    @pytest.mark.asyncio
    async def test_default_mode(self):
        """Test default mode is subprocess"""
        sandbox = await create_sandbox()
        
        assert isinstance(sandbox, SubprocessSandbox)
