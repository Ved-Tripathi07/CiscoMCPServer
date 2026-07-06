"""MCP Server - Main entry point for the Cisco MCP Server."""

from __future__ import annotations

import json
import os
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcp_server.config import get_settings
from mcp_server.tools.execute_commands import ConfigCommandTool, ExecCommandTool
from mcp_server.utils.logger import setup_logger

# Initialize settings and logger
settings = get_settings()
logger = setup_logger(
    name="mcp_server",
    level=settings.logging.level,
    log_file=settings.logging.log_file,
)

# Initialize FastMCP server
host = os.environ.get("MCP_HOST", "0.0.0.0")
port = int(os.environ.get("MCP_PORT", "8000"))

app = FastMCP(
    "cisco-mcp-server",
    host=host,
    port=port,
)

# Initialize tools
exec_tool = ExecCommandTool()
config_tool = ConfigCommandTool()


@app.tool()
async def execute_exec_command(device: str, commands: list[str]) -> str:
    """Execute operational/exec mode CLI commands on a Cisco device over SSH.

    Use this for commands that run in privileged exec mode:
    show, ping, traceroute, clear, dir, copy, terminal, etc.
    Do NOT use this for configuration commands.

    Args:
        device: Hostname or IP address of the target Cisco device.
        commands: List of exec/operational commands to execute.
            Examples: show version, show ip route, ping 8.8.8.8,
            clear ip bgp *, traceroute 1.1.1.1
    """
    logger.info(f"Tool invoked: execute_exec_command | device={device}")
    result = await exec_tool.execute({"device": device, "commands": commands})
    return json.dumps(result, indent=2)


@app.tool()
async def execute_config_command(device: str, commands: list[str]) -> str:
    """Execute configuration mode commands on a Cisco device over SSH.

    Use this for commands that require configure terminal mode:
    interface, ip address, router, hostname, access-list, etc.
    The server automatically handles: enable → configure terminal →
    commands → end. Do NOT include 'conf t', 'enable', or 'end' in commands.

    Args:
        device: Hostname or IP address of the target Cisco device.
        commands: List of configuration commands to execute.
            Examples: interface Loopback0, ip address 10.0.0.1 255.255.255.0,
            router ospf 1, hostname R1.
            Do NOT include 'configure terminal', 'end', or 'enable'.
    """
    logger.info(f"Tool invoked: execute_config_command | device={device}")
    result = await config_tool.execute({"device": device, "commands": commands})
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "sse").lower()
    logger.info(f"Starting Cisco MCP Server ({transport}) on {host}:{port}...")
    app.run(transport=transport)
