"""Cisco IOS/IOS-XE connector using Scrapli."""

from __future__ import annotations

import asyncio
from typing import Any

from scrapli import Scrapli
from scrapli.exceptions import ScrapliAuthenticationFailed, ScrapliConnectionError, ScrapliTimeout

from mcp_server.connectors.base import BaseConnector
from mcp_server.models import CommandMode, CommandResult
from mcp_server.utils.exceptions import (
    AuthenticationError,
    CommandExecutionError,
    ConnectionError,
    TimeoutError,
)
from mcp_server.utils.logger import get_logger

logger = get_logger("mcp_server.connectors.cisco")


class CiscoIOSConnector(BaseConnector):
    """Cisco IOS/IOS-XE connector implementation using Scrapli.

    Uses synchronous Scrapli with paramiko transport (best legacy SSH support)
    wrapped in asyncio.to_thread for non-blocking async compatibility.

    Handles:
    - SSH connection lifecycle (including legacy key exchange algorithms)
    - Pagination disabling (terminal length 0)
    - Show command execution
    - Configuration mode management (enable -> conf t -> commands -> end)
    """

    PLATFORM = "cisco_iosxe"

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 22,
        timeout: int = 30,
        enable_password: str | None = None,
        transport: str = "paramiko",
        **kwargs: Any,
    ) -> None:
        """Initialize the Cisco IOS connector.

        Args:
            host: Device hostname or IP address.
            username: SSH username.
            password: SSH password.
            port: SSH port.
            timeout: Connection timeout in seconds.
            enable_password: Enable mode password.
            transport: Scrapli transport plugin (paramiko for legacy device support).
            **kwargs: Additional Scrapli parameters.
        """
        super().__init__(
            host=host,
            username=username,
            password=password,
            port=port,
            timeout=timeout,
            enable_password=enable_password,
        )
        self._transport = transport
        self._connection: Scrapli | None = None
        self._extra_kwargs = kwargs

    async def connect(self) -> None:
        """Establish SSH connection to the Cisco device.

        Raises:
            AuthenticationError: If SSH authentication fails.
            ConnectionError: If the device is unreachable.
            TimeoutError: If connection times out.
        """
        logger.info(f"Connecting to {self.host}:{self.port}")

        device_config: dict[str, Any] = {
            "host": self.host,
            "port": self.port,
            "auth_username": self.username,
            "auth_password": self.password,
            "auth_strict_key": False,
            "transport": self._transport,
            "platform": self.PLATFORM,
            "timeout_socket": self.timeout,
            "timeout_transport": self.timeout,
            "timeout_ops": self.timeout,
        }

        if self.enable_password:
            device_config["auth_secondary"] = self.enable_password

        device_config.update(self._extra_kwargs)

        try:
            self._connection = Scrapli(**device_config)
            await asyncio.to_thread(self._connection.open)
            logger.info(f"Connected to {self.host}")
        except ScrapliAuthenticationFailed as e:
            logger.error(f"Authentication failed for {self.host}: {e}")
            raise AuthenticationError(
                message=f"Authentication failed for device {self.host}.",
                device=self.host,
            ) from e
        except ScrapliTimeout as e:
            logger.error(f"Connection timeout for {self.host}: {e}")
            raise TimeoutError(
                message=f"Connection to {self.host} timed out after {self.timeout}s.",
                device=self.host,
            ) from e
        except (ScrapliConnectionError, OSError) as e:
            logger.error(f"Connection failed to {self.host}: {e}")
            raise ConnectionError(
                message=f"Failed to connect to {self.host}: {str(e)}",
                device=self.host,
            ) from e

    async def disconnect(self) -> None:
        """Close the SSH connection."""
        if self._connection:
            try:
                await asyncio.to_thread(self._connection.close)
                logger.info(f"Disconnected from {self.host}")
            except Exception as e:
                logger.warning(f"Error disconnecting from {self.host}: {e}")
            finally:
                self._connection = None

    async def execute_show_commands(self, commands: list[str]) -> list[CommandResult]:
        """Execute operational/show commands.

        Flow:
        1. Disable pagination (terminal length 0)
        2. Execute each command sequentially
        3. Collect and return outputs

        Args:
            commands: List of operational CLI commands.

        Returns:
            List of CommandResult with output for each command.

        Raises:
            CommandExecutionError: If a command fails.
            ConnectionError: If not connected.
        """
        self._ensure_connected()

        results: list[CommandResult] = []

        try:
            # Disable pagination
            await asyncio.to_thread(self._connection.send_command, "terminal length 0")

            for cmd in commands:
                logger.debug(f"Executing show command on {self.host}: {cmd}")
                response = await asyncio.to_thread(self._connection.send_command, cmd)

                if response.failed:
                    results.append(
                        CommandResult(
                            command=cmd,
                            output=response.result,
                            error=f"Command failed: {response.result}",
                        )
                    )
                else:
                    results.append(
                        CommandResult(command=cmd, output=response.result)
                    )

        except ScrapliTimeout as e:
            raise TimeoutError(
                message=f"Command execution timed out on {self.host}.",
                device=self.host,
            ) from e
        except Exception as e:
            raise CommandExecutionError(
                message=f"Error executing commands on {self.host}: {str(e)}",
                device=self.host,
            ) from e

        return results

    async def execute_config_commands(self, commands: list[str]) -> list[CommandResult]:
        """Execute configuration commands.

        Flow:
        1. Enter enable mode
        2. Enter config mode (configure terminal)
        3. Execute each command
        4. Exit config mode (end)

        Args:
            commands: List of configuration CLI commands.

        Returns:
            List of CommandResult with status for each command.

        Raises:
            CommandExecutionError: If configuration fails.
            ConnectionError: If not connected.
        """
        self._ensure_connected()

        results: list[CommandResult] = []

        try:
            # Enter privileged exec mode
            await asyncio.to_thread(self._connection.acquire_priv, "privilege_exec")

            # Send config commands using Scrapli's built-in config mode handling
            response = await asyncio.to_thread(self._connection.send_configs, commands)

            for i, individual_response in enumerate(response):
                cmd = commands[i] if i < len(commands) else "unknown"
                if individual_response.failed:
                    results.append(
                        CommandResult(
                            command=cmd,
                            status="failed",
                            error=individual_response.result,
                        )
                    )
                else:
                    results.append(
                        CommandResult(command=cmd, status="success")
                    )

        except ScrapliTimeout as e:
            raise TimeoutError(
                message=f"Configuration timed out on {self.host}.",
                device=self.host,
            ) from e
        except Exception as e:
            raise CommandExecutionError(
                message=f"Configuration error on {self.host}: {str(e)}",
                device=self.host,
            ) from e

        return results

    def _ensure_connected(self) -> None:
        """Verify that the connection is active.

        Raises:
            ConnectionError: If not connected.
        """
        if self._connection is None:
            raise ConnectionError(
                message=f"Not connected to {self.host}. Call connect() first.",
                device=self.host,
            )
