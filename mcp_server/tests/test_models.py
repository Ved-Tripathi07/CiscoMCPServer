"""Unit tests for Pydantic models."""

import pytest
from pydantic import ValidationError

from mcp_server.models import (
    CommandMode,
    CommandResult,
    ExecuteCommandsRequest,
    ExecuteCommandsResponse,
)


class TestExecuteCommandsRequest:
    """Tests for the request model."""

    def test_valid_request(self) -> None:
        req = ExecuteCommandsRequest(device="10.10.10.1", commands=["show version"])
        assert req.device == "10.10.10.1"
        assert req.commands == ["show version"]

    def test_multiple_commands(self) -> None:
        req = ExecuteCommandsRequest(
            device="router1",
            commands=["show version", "show ip route"],
        )
        assert len(req.commands) == 2

    def test_commands_stripped(self) -> None:
        req = ExecuteCommandsRequest(
            device="10.0.0.1",
            commands=["  show version  ", "  show ip route  "],
        )
        assert req.commands == ["show version", "show ip route"]

    def test_empty_device_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteCommandsRequest(device="", commands=["show version"])

    def test_empty_commands_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteCommandsRequest(device="10.0.0.1", commands=[])

    def test_empty_string_command_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteCommandsRequest(device="10.0.0.1", commands=["show version", ""])

    def test_whitespace_only_command_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteCommandsRequest(device="10.0.0.1", commands=["   "])


class TestExecuteCommandsResponse:
    """Tests for the response model."""

    def test_success_response(self) -> None:
        resp = ExecuteCommandsResponse(
            success=True,
            mode=CommandMode.EXEC,
            device="10.10.10.1",
            execution_time=1.5,
            results=[CommandResult(command="show version", output="Cisco IOS...")],
        )
        data = resp.to_dict()
        assert data["success"] is True
        assert data["mode"] == "exec"
        assert data["execution_time"] == 1.5
        assert len(data["results"]) == 1

    def test_failure_response(self) -> None:
        resp = ExecuteCommandsResponse(
            success=False,
            device="10.10.10.1",
            error="Authentication failed",
        )
        data = resp.to_dict()
        assert data["success"] is False
        assert "error" in data
        assert "results" not in data
        assert "mode" not in data

    def test_config_response(self) -> None:
        resp = ExecuteCommandsResponse(
            success=True,
            mode=CommandMode.CONFIG,
            device="10.10.10.1",
            execution_time=2.1,
            results=[CommandResult(command="hostname R1", status="success")],
        )
        data = resp.to_dict()
        assert data["mode"] == "config"
        assert data["results"][0]["status"] == "success"
