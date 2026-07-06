"""Pydantic models for request/response schemas."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class CommandMode(str, Enum):
    """Execution mode for commands."""

    EXEC = "exec"
    CONFIG = "config"


class ExecuteCommandsRequest(BaseModel):
    """Input schema for exec/config command tools."""

    device: str = Field(
        ...,
        description="Hostname or IP address of the target Cisco device.",
        min_length=1,
        max_length=253,
    )
    commands: list[str] = Field(
        ...,
        description="List of CLI commands to execute on the device.",
        min_length=1,
    )

    @field_validator("commands")
    @classmethod
    def validate_commands_not_empty(cls, v: list[str]) -> list[str]:
        """Ensure all commands are non-empty strings."""
        for i, cmd in enumerate(v):
            if not isinstance(cmd, str):
                raise ValueError(f"Command at index {i} must be a string.")
            if not cmd.strip():
                raise ValueError(f"Command at index {i} is empty.")
        return [cmd.strip() for cmd in v]


class CommandResult(BaseModel):
    """Result for a single command execution."""

    command: str
    output: str | None = None
    status: str | None = None
    error: str | None = None


class ExecuteCommandsResponse(BaseModel):
    """Output schema for command execution tools."""

    success: bool
    mode: CommandMode | None = None
    device: str
    execution_time: float | None = None
    results: list[CommandResult] | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize response, excluding None values."""
        data = self.model_dump(exclude_none=True)
        return data
