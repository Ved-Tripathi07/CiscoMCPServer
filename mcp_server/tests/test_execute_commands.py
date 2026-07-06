"""Unit tests for the exec and config command tools."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from mcp_server.models import CommandMode, CommandResult
from mcp_server.tools.execute_commands import ConfigCommandTool, ExecCommandTool
from mcp_server.utils.exceptions import (
    AuthenticationError,
    ConnectionError,
    TimeoutError,
)
from mcp_server.validation.validator import InputValidator


@pytest.fixture
def exec_tool() -> ExecCommandTool:
    """Create an exec tool instance with no inventory restriction."""
    validator = InputValidator(inventory_path="/nonexistent/path/devices.yaml")
    return ExecCommandTool(validator=validator)


@pytest.fixture
def config_tool() -> ConfigCommandTool:
    """Create a config tool instance with no inventory restriction."""
    validator = InputValidator(inventory_path="/nonexistent/path/devices.yaml")
    return ConfigCommandTool(validator=validator)


class TestExecToolValidation:
    """Tests for input validation through the exec tool."""

    @pytest.mark.asyncio
    async def test_missing_device(self, exec_tool: ExecCommandTool) -> None:
        result = await exec_tool.execute({"commands": ["show version"]})
        assert result["success"] is False
        assert "error" in result

    @pytest.mark.asyncio
    async def test_missing_commands(self, exec_tool: ExecCommandTool) -> None:
        result = await exec_tool.execute({"device": "10.0.0.1"})
        assert result["success"] is False
        assert "error" in result

    @pytest.mark.asyncio
    async def test_empty_commands(self, exec_tool: ExecCommandTool) -> None:
        result = await exec_tool.execute({"device": "10.0.0.1", "commands": []})
        assert result["success"] is False

    @pytest.mark.asyncio
    async def test_dangerous_command_blocked(self, exec_tool: ExecCommandTool) -> None:
        result = await exec_tool.execute({"device": "10.0.0.1", "commands": ["reload"]})
        assert result["success"] is False
        assert "dangerous" in result["error"].lower() or "blocked" in result["error"].lower()


class TestExecToolExecution:
    """Tests for exec command execution (mocked connector)."""

    @pytest.mark.asyncio
    async def test_show_command_success(self, exec_tool: ExecCommandTool) -> None:
        mock_results = [CommandResult(command="show version", output="Cisco IOS XE...")]

        with patch(
            "mcp_server.tools.execute_commands.CiscoIOSConnector"
        ) as MockConnector:
            instance = AsyncMock()
            instance.execute = AsyncMock(return_value=mock_results)
            instance.__aenter__ = AsyncMock(return_value=instance)
            instance.__aexit__ = AsyncMock(return_value=None)
            MockConnector.return_value = instance

            result = await exec_tool.execute({
                "device": "10.0.0.1",
                "commands": ["show version"],
            })

        assert result["success"] is True
        assert result["mode"] == "exec"
        assert len(result["results"]) == 1
        assert result["results"][0]["command"] == "show version"

    @pytest.mark.asyncio
    async def test_authentication_error(self, exec_tool: ExecCommandTool) -> None:
        with patch(
            "mcp_server.tools.execute_commands.CiscoIOSConnector"
        ) as MockConnector:
            instance = AsyncMock()
            instance.__aenter__ = AsyncMock(
                side_effect=AuthenticationError(
                    message="Authentication failed", device="10.0.0.1"
                )
            )
            instance.__aexit__ = AsyncMock(return_value=None)
            MockConnector.return_value = instance

            result = await exec_tool.execute({
                "device": "10.0.0.1",
                "commands": ["show version"],
            })

        assert result["success"] is False
        assert "authentication" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_connection_error(self, exec_tool: ExecCommandTool) -> None:
        with patch(
            "mcp_server.tools.execute_commands.CiscoIOSConnector"
        ) as MockConnector:
            instance = AsyncMock()
            instance.__aenter__ = AsyncMock(
                side_effect=ConnectionError(
                    message="Failed to connect to 10.0.0.1", device="10.0.0.1"
                )
            )
            instance.__aexit__ = AsyncMock(return_value=None)
            MockConnector.return_value = instance

            result = await exec_tool.execute({
                "device": "10.0.0.1",
                "commands": ["show version"],
            })

        assert result["success"] is False
        assert "connect" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_timeout_error(self, exec_tool: ExecCommandTool) -> None:
        with patch(
            "mcp_server.tools.execute_commands.CiscoIOSConnector"
        ) as MockConnector:
            instance = AsyncMock()
            instance.__aenter__ = AsyncMock(
                side_effect=TimeoutError(
                    message="Connection timed out", device="10.0.0.1"
                )
            )
            instance.__aexit__ = AsyncMock(return_value=None)
            MockConnector.return_value = instance

            result = await exec_tool.execute({
                "device": "10.0.0.1",
                "commands": ["show version"],
            })

        assert result["success"] is False
        assert "timed out" in result["error"].lower()


class TestConfigToolExecution:
    """Tests for config command execution (mocked connector)."""

    @pytest.mark.asyncio
    async def test_config_command_success(self, config_tool: ConfigCommandTool) -> None:
        mock_results = [CommandResult(command="hostname R1", status="success")]

        with patch(
            "mcp_server.tools.execute_commands.CiscoIOSConnector"
        ) as MockConnector:
            instance = AsyncMock()
            instance.execute = AsyncMock(return_value=mock_results)
            instance.__aenter__ = AsyncMock(return_value=instance)
            instance.__aexit__ = AsyncMock(return_value=None)
            MockConnector.return_value = instance

            result = await config_tool.execute({
                "device": "10.0.0.1",
                "commands": ["hostname R1"],
            })

        assert result["success"] is True
        assert result["mode"] == "config"
        assert result["results"][0]["status"] == "success"

    @pytest.mark.asyncio
    async def test_managed_command_rejected(self, config_tool: ConfigCommandTool) -> None:
        result = await config_tool.execute({
            "device": "10.0.0.1",
            "commands": ["configure terminal"],
        })
        assert result["success"] is False
        assert "managed automatically" in result["error"]
