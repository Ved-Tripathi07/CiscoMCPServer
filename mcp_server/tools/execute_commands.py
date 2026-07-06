"""MCP Tools: execute_exec_command & execute_config_command."""

from __future__ import annotations

import time
from typing import Any

from mcp_server.audit.audit_logger import AuditLogger
from mcp_server.config import SSHSettings, get_settings
from mcp_server.connectors.cisco import CiscoIOSConnector
from mcp_server.models import (
    CommandMode,
    CommandResult,
    ExecuteCommandsRequest,
    ExecuteCommandsResponse,
)
from mcp_server.utils.exceptions import (
    MCPServerError,
    ValidationError,
)
from mcp_server.utils.logger import get_logger
from mcp_server.validation.validator import InputValidator

logger = get_logger("mcp_server.tools")


class BaseCommandTool:
    """Base class for command execution tools.

    Shared logic for validation, connection, error handling, and audit.
    """

    def __init__(
        self,
        mode: CommandMode,
        validator: InputValidator | None = None,
        audit_logger: AuditLogger | None = None,
        ssh_settings: SSHSettings | None = None,
    ) -> None:
        self._mode = mode
        self._validator = validator or InputValidator()
        self._audit = audit_logger or AuditLogger()
        self._ssh_settings = ssh_settings or get_settings().ssh

    async def execute(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Execute the tool with the given arguments.

        Args:
            arguments: Dictionary with 'device' and 'commands' keys.

        Returns:
            Response dictionary matching the output schema.
        """
        device = arguments.get("device", "")
        commands = arguments.get("commands", [])

        # Parse and validate request
        try:
            request = ExecuteCommandsRequest(device=device, commands=commands)
        except Exception as e:
            error_msg = f"Invalid input: {str(e)}"
            logger.warning(f"Validation error: {error_msg}")
            self._audit.log_validation_failure(
                device=device, commands=commands, error=error_msg
            )
            return ExecuteCommandsResponse(
                success=False, device=device, error=error_msg
            ).to_dict()

        # Run validation (dangerous commands, device check)
        try:
            self._validator.validate(request)
        except ValidationError as e:
            logger.warning(f"Validation failed for {device}: {e.message}")
            self._audit.log_validation_failure(
                device=device, commands=commands, error=e.message
            )
            return ExecuteCommandsResponse(
                success=False, device=device, error=e.message
            ).to_dict()

        # Execute commands on device
        start_time = time.time()
        try:
            results = await self._execute_on_device(request)
            execution_time = time.time() - start_time

            self._audit.log_execution(
                device=device,
                commands=commands,
                mode=self._mode,
                success=True,
                execution_time=execution_time,
            )

            return ExecuteCommandsResponse(
                success=True,
                mode=self._mode,
                device=device,
                execution_time=round(execution_time, 2),
                results=results,
            ).to_dict()

        except MCPServerError as e:
            execution_time = time.time() - start_time
            logger.error(f"Execution error on {device}: {e.message}")
            self._audit.log_execution(
                device=device,
                commands=commands,
                mode=self._mode,
                success=False,
                execution_time=execution_time,
                error=e.message,
            )
            return ExecuteCommandsResponse(
                success=False, device=device, error=e.message
            ).to_dict()

        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = "An unexpected error occurred during execution."
            logger.exception(f"Unexpected error on {device}: {e}")
            self._audit.log_execution(
                device=device,
                commands=commands,
                mode=self._mode,
                success=False,
                execution_time=execution_time,
                error=error_msg,
            )
            return ExecuteCommandsResponse(
                success=False, device=device, error=error_msg
            ).to_dict()

    async def _execute_on_device(
        self, request: ExecuteCommandsRequest
    ) -> list[CommandResult]:
        """Connect to device and execute commands."""
        connector = CiscoIOSConnector(
            host=request.device,
            username=self._ssh_settings.username,
            password=self._ssh_settings.password,
            port=self._ssh_settings.port,
            timeout=self._ssh_settings.timeout,
            enable_password=self._ssh_settings.enable_password or None,
        )

        async with connector:
            return await connector.execute(request.commands, self._mode)


class ExecCommandTool(BaseCommandTool):
    """Tool for executing operational/exec mode commands (show, ping, clear, etc.)."""

    def __init__(
        self,
        validator: InputValidator | None = None,
        audit_logger: AuditLogger | None = None,
        ssh_settings: SSHSettings | None = None,
    ) -> None:
        super().__init__(
            mode=CommandMode.EXEC,
            validator=validator,
            audit_logger=audit_logger,
            ssh_settings=ssh_settings,
        )


class ConfigCommandTool(BaseCommandTool):
    """Tool for executing configuration mode commands."""

    def __init__(
        self,
        validator: InputValidator | None = None,
        audit_logger: AuditLogger | None = None,
        ssh_settings: SSHSettings | None = None,
    ) -> None:
        super().__init__(
            mode=CommandMode.CONFIG,
            validator=validator,
            audit_logger=audit_logger,
            ssh_settings=ssh_settings,
        )
