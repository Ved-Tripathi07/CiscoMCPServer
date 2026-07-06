"""Abstract base connector for network device communication."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from mcp_server.models import CommandMode, CommandResult


class BaseConnector(ABC):
    """Abstract base class for network device connectors.

    All vendor-specific connectors must implement this interface.
    This ensures the MCP tool layer remains vendor-independent.
    """

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 22,
        timeout: int = 30,
        enable_password: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the connector.

        Args:
            host: Device hostname or IP address.
            username: SSH username.
            password: SSH password.
            port: SSH port number.
            timeout: Connection timeout in seconds.
            enable_password: Enable/privilege mode password.
            **kwargs: Additional vendor-specific parameters.
        """
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.timeout = timeout
        self.enable_password = enable_password

    @abstractmethod
    async def connect(self) -> None:
        """Establish SSH connection to the device.

        Raises:
            ConnectionError: If the connection cannot be established.
            AuthenticationError: If authentication fails.
        """
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Close the SSH connection."""
        ...

    @abstractmethod
    async def execute_show_commands(self, commands: list[str]) -> list[CommandResult]:
        """Execute operational/show commands on the device.

        Args:
            commands: List of operational CLI commands.

        Returns:
            List of CommandResult with command output.
        """
        ...

    @abstractmethod
    async def execute_config_commands(self, commands: list[str]) -> list[CommandResult]:
        """Execute configuration commands on the device.

        The connector handles entering and exiting config mode.

        Args:
            commands: List of configuration CLI commands.

        Returns:
            List of CommandResult with status for each command.
        """
        ...

    async def execute(
        self, commands: list[str], mode: CommandMode
    ) -> list[CommandResult]:
        """Execute commands in the specified mode.

        Args:
            commands: List of CLI commands.
            mode: EXEC or CONFIG mode.

        Returns:
            List of CommandResult objects.
        """
        if mode == CommandMode.EXEC:
            return await self.execute_show_commands(commands)
        return await self.execute_config_commands(commands)

    async def __aenter__(self) -> "BaseConnector":
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.disconnect()
