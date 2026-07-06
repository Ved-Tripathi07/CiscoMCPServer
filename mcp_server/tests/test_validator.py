"""Unit tests for the input validator."""

import pytest

from mcp_server.models import ExecuteCommandsRequest
from mcp_server.utils.exceptions import (
    DangerousCommandError,
    DeviceNotFoundError,
    ValidationError,
)
from mcp_server.validation.validator import InputValidator


@pytest.fixture
def validator_no_inventory() -> InputValidator:
    """Validator without inventory (allows any device)."""
    return InputValidator(inventory_path="/nonexistent/path/devices.yaml")


@pytest.fixture
def validator_with_inventory(tmp_path) -> InputValidator:
    """Validator with a test inventory file."""
    inventory_file = tmp_path / "devices.yaml"
    inventory_file.write_text(
        """
devices:
  "10.10.10.1":
    hostname: "R1"
    platform: "cisco_iosxe"
  "10.10.10.2":
    hostname: "R2"
    platform: "cisco_iosxe"
"""
    )
    return InputValidator(inventory_path=str(inventory_file))


class TestDeviceValidation:
    """Tests for device existence validation."""

    def test_device_allowed_no_inventory(self, validator_no_inventory: InputValidator) -> None:
        request = ExecuteCommandsRequest(device="192.168.1.1", commands=["show version"])
        validator_no_inventory.validate(request)  # Should not raise

    def test_device_found_in_inventory(self, validator_with_inventory: InputValidator) -> None:
        request = ExecuteCommandsRequest(device="10.10.10.1", commands=["show version"])
        validator_with_inventory.validate(request)  # Should not raise

    def test_device_not_in_inventory(self, validator_with_inventory: InputValidator) -> None:
        request = ExecuteCommandsRequest(device="192.168.99.99", commands=["show version"])
        with pytest.raises(DeviceNotFoundError):
            validator_with_inventory.validate(request)


class TestDangerousCommands:
    """Tests for dangerous command blocking."""

    @pytest.mark.parametrize(
        "command",
        [
            "reload",
            "write erase",
            "erase startup-config",
            "format flash:",
            "delete flash:vlan.dat",
            "debug ip ospf",
        ],
    )
    def test_dangerous_commands_blocked(
        self, validator_no_inventory: InputValidator, command: str
    ) -> None:
        request = ExecuteCommandsRequest(device="10.0.0.1", commands=[command])
        with pytest.raises(DangerousCommandError):
            validator_no_inventory.validate(request)

    def test_safe_commands_allowed(self, validator_no_inventory: InputValidator) -> None:
        request = ExecuteCommandsRequest(
            device="10.0.0.1", commands=["show version", "show ip route"]
        )
        validator_no_inventory.validate(request)  # Should not raise


class TestManagedCommands:
    """Tests for managed command rejection."""

    @pytest.mark.parametrize(
        "command",
        ["configure terminal", "conf t", "end", "exit", "enable"],
    )
    def test_managed_commands_rejected(
        self, validator_no_inventory: InputValidator, command: str
    ) -> None:
        request = ExecuteCommandsRequest(device="10.0.0.1", commands=[command])
        with pytest.raises(ValidationError, match="managed automatically"):
            validator_no_inventory.validate(request)
