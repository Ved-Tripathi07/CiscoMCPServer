"""Input validation for command execution tools."""

from __future__ import annotations

from mcp_server.models import ExecuteCommandsRequest
from mcp_server.utils.exceptions import (
    DangerousCommandError,
    ValidationError,
)


# Commands that are blocked for safety reasons
DANGEROUS_COMMANDS: tuple[str, ...] = (
    "reload",
    "write erase",
    "erase startup-config",
    "format",
    "delete flash:",
    "debug",
    "squeeze",
    "erase nvram:",
)

# Commands the MCP server manages automatically (user should not send these)
MANAGED_COMMANDS: tuple[str, ...] = (
    "configure terminal",
    "conf t",
    "end",
    "exit",
    "enable",
)


class InputValidator:
    """Validates and sanitizes input for command execution tools.

    Performs:
    - Command list structure validation
    - Dangerous command blocking
    - Command normalization
    """

    def __init__(
        self,
        dangerous_commands: tuple[str, ...] | None = None,
    ) -> None:
        """Initialize the validator.

        Args:
            dangerous_commands: Tuple of blocked command patterns.
        """
        self._dangerous_commands = dangerous_commands or DANGEROUS_COMMANDS

    def validate(self, request: ExecuteCommandsRequest) -> None:
        """Run all validations on the request.

        Args:
            request: The parsed request model.

        Raises:
            DangerousCommandError: A blocked command was found.
            ValidationError: Other validation failures.
        """
        normalized_commands = self._normalize_commands(request.commands)
        self._check_dangerous_commands(normalized_commands, request.device)
        self._check_managed_commands(normalized_commands, request.device)

    def _normalize_commands(self, commands: list[str]) -> list[str]:
        """Normalize commands by stripping whitespace."""
        return [cmd.strip() for cmd in commands]

    def _check_dangerous_commands(self, commands: list[str], device: str) -> None:
        """Check for dangerous/blocked commands.

        Args:
            commands: Normalized command list.
            device: Target device identifier.

        Raises:
            DangerousCommandError: If any command matches a blocked pattern.
        """
        for cmd in commands:
            cmd_lower = cmd.lower()
            for dangerous in self._dangerous_commands:
                if cmd_lower.startswith(dangerous.lower()):
                    raise DangerousCommandError(command=cmd, device=device)

    def _check_managed_commands(self, commands: list[str], device: str) -> None:
        """Reject commands that the server manages automatically.

        Args:
            commands: Normalized command list.
            device: Target device identifier.

        Raises:
            ValidationError: If user sends a managed command.
        """
        for cmd in commands:
            cmd_lower = cmd.lower().strip()
            for managed in MANAGED_COMMANDS:
                if cmd_lower == managed.lower():
                    raise ValidationError(
                        message=(
                            f"Command '{cmd}' is managed automatically by the server. "
                            "Do not include it in the command list."
                        ),
                        device=device,
                    )
