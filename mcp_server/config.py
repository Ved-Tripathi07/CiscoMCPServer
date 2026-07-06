"""Configuration management for the MCP server."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings


class SSHSettings(BaseSettings):
    """SSH connection settings loaded from environment variables."""

    username: str = Field(default="admin", alias="CISCO_USERNAME")
    password: str = Field(default="", alias="CISCO_PASSWORD")
    enable_password: str = Field(default="", alias="CISCO_ENABLE_PASSWORD")
    timeout: int = Field(default=30, alias="SSH_TIMEOUT")
    port: int = Field(default=22, alias="SSH_PORT")

    model_config = {"env_file": ".env", "extra": "ignore"}


class LoggingSettings(BaseSettings):
    """Logging configuration."""

    level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: str = Field(default="mcp_server/logs/server.log", alias="LOG_FILE")
    audit_log_file: str = Field(default="mcp_server/logs/audit.log", alias="AUDIT_LOG_FILE")

    model_config = {"env_file": ".env", "extra": "ignore"}


class Settings(BaseSettings):
    """Top-level application settings."""

    ssh: SSHSettings = Field(default_factory=SSHSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)

    model_config = {"extra": "ignore"}


def load_device_inventory(inventory_path: str | None = None) -> dict[str, dict]:
    """Load device inventory from YAML file.

    Args:
        inventory_path: Path to the devices.yaml file.
            Defaults to mcp_server/inventory/devices.yaml.

    Returns:
        Dictionary mapping device identifiers to their configuration.
    """
    if inventory_path is None:
        inventory_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "inventory", "devices.yaml"
        )

    path = Path(inventory_path)
    if not path.exists():
        return {}

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if data is None:
        return {}

    return data.get("devices", {})


def get_settings() -> Settings:
    """Create and return application settings."""
    return Settings()
