"""Audit logger for tracking all command executions."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp_server.models import CommandMode
from mcp_server.utils.logger import get_logger


class AuditLogger:
    """Structured audit logger for command execution tracking.

    Records every execution request with:
    - Timestamp (UTC)
    - Device
    - User/caller
    - Commands
    - Execution mode
    - Execution time
    - Success/failure status
    - Error details (if any)

    Audit logs are written as JSON lines for easy parsing and analysis.
    """

    def __init__(self, audit_log_file: str | None = None) -> None:
        """Initialize the audit logger.

        Args:
            audit_log_file: Path to the audit log file.
                Defaults to mcp_server/logs/audit.log.
        """
        if audit_log_file is None:
            audit_log_file = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "mcp_server",
                "logs",
                "audit.log",
            )

        self._log_file = Path(audit_log_file)
        self._log_file.parent.mkdir(parents=True, exist_ok=True)

        # Set up a dedicated file logger for audit
        self._logger = logging.getLogger("mcp_server.audit")
        if not self._logger.handlers:
            self._logger.setLevel(logging.INFO)
            handler = logging.FileHandler(self._log_file, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(message)s"))
            self._logger.addHandler(handler)
            self._logger.propagate = False

        self._app_logger = get_logger("mcp_server.audit")

    def log_execution(
        self,
        device: str,
        commands: list[str],
        mode: CommandMode | None,
        success: bool,
        execution_time: float | None = None,
        user: str | None = None,
        error: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Record an execution event to the audit log.

        Args:
            device: Target device identifier.
            commands: List of commands that were executed.
            mode: Execution mode (SHOW or CONFIG).
            success: Whether execution succeeded.
            execution_time: Time taken in seconds.
            user: User or caller identifier.
            error: Error message if execution failed.
            metadata: Additional metadata to include.
        """
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "device": device,
            "user": user or "mcp_client",
            "commands": commands,
            "mode": mode.value if mode else None,
            "success": success,
            "execution_time_seconds": round(execution_time, 3) if execution_time else None,
            "error": error,
        }

        if metadata:
            entry["metadata"] = metadata

        # Remove None values for cleaner logs
        entry = {k: v for k, v in entry.items() if v is not None}

        # Write as JSON line
        self._logger.info(json.dumps(entry, default=str))

        # Also log to application logger for visibility
        status = "SUCCESS" if success else "FAILED"
        self._app_logger.info(
            f"[AUDIT] {status} | device={device} | mode={mode.value if mode else 'N/A'} | "
            f"commands={len(commands)} | time={execution_time:.3f}s"
            if execution_time
            else f"[AUDIT] {status} | device={device} | mode={mode.value if mode else 'N/A'} | "
            f"commands={len(commands)}"
        )

    def log_validation_failure(
        self,
        device: str,
        commands: list[str],
        error: str,
        user: str | None = None,
    ) -> None:
        """Record a validation failure to the audit log.

        Args:
            device: Target device identifier.
            commands: Commands that failed validation.
            error: Validation error message.
            user: User or caller identifier.
        """
        self.log_execution(
            device=device,
            commands=commands,
            mode=None,
            success=False,
            error=f"VALIDATION: {error}",
            user=user,
        )
