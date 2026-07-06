"""Custom exception classes for the MCP server."""

from __future__ import annotations


class MCPServerError(Exception):
    """Base exception for all MCP server errors."""

    def __init__(self, message: str, device: str | None = None) -> None:
        self.message = message
        self.device = device
        super().__init__(message)


class ValidationError(MCPServerError):
    """Raised when input validation fails."""

    pass


class DangerousCommandError(ValidationError):
    """Raised when a dangerous/blocked command is detected."""

    def __init__(self, command: str, device: str | None = None) -> None:
        self.command = command
        super().__init__(
            message=f"Blocked dangerous command: '{command}'",
            device=device,
        )


class MixedCommandError(ValidationError):
    """Raised when operational and configuration commands are mixed."""

    def __init__(self, device: str | None = None) -> None:
        super().__init__(
            message="Mixed operational and configuration commands are not allowed.",
            device=device,
        )


class DeviceNotFoundError(ValidationError):
    """Raised when the target device is not in the inventory."""

    def __init__(self, device: str) -> None:
        super().__init__(
            message=f"Device '{device}' not found in inventory.",
            device=device,
        )


class ConnectionError(MCPServerError):
    """Raised when SSH connection to device fails."""

    pass


class AuthenticationError(MCPServerError):
    """Raised when device authentication fails."""

    pass


class CommandExecutionError(MCPServerError):
    """Raised when command execution on device fails."""

    def __init__(self, message: str, command: str | None = None, device: str | None = None) -> None:
        self.command = command
        super().__init__(message=message, device=device)


class TimeoutError(MCPServerError):
    """Raised when device communication times out."""

    pass
