"""Command classifier for determining operational vs configuration mode."""

from __future__ import annotations

from mcp_server.models import CommandMode


# Prefixes that indicate operational (exec) mode commands
OPERATIONAL_PREFIXES: tuple[str, ...] = (
    "show",
    "ping",
    "traceroute",
    "dir",
    "more",
    "verify",
    "clear",
    "terminal",
    "undebug",
    "tclsh",
    "ssh",
    "telnet",
    "copy",
    "write memory",
    "write mem",
    "wr",
)


class CommandClassifier:
    """Classifies CLI commands as operational or configuration.

    This classifier is vendor-independent and can be extended by
    subclassing and overriding the operational_prefixes property.
    """

    def __init__(self, operational_prefixes: tuple[str, ...] | None = None) -> None:
        """Initialize the classifier.

        Args:
            operational_prefixes: Tuple of command prefixes that indicate
                operational mode. Defaults to Cisco operational prefixes.
        """
        self._operational_prefixes = operational_prefixes or OPERATIONAL_PREFIXES

    @property
    def operational_prefixes(self) -> tuple[str, ...]:
        """Return the configured operational command prefixes."""
        return self._operational_prefixes

    def is_operational(self, command: str) -> bool:
        """Determine if a single command is operational (show mode).

        Args:
            command: A CLI command string.

        Returns:
            True if the command is operational, False if configuration.
        """
        normalized = command.strip().lower()
        return any(normalized.startswith(prefix) for prefix in self._operational_prefixes)

    def classify_commands(self, commands: list[str]) -> CommandMode:
        """Classify a list of commands as operational or configuration.

        All commands must be the same type. If any command is configuration,
        the entire batch is treated as configuration.

        Args:
            commands: List of CLI commands.

        Returns:
            CommandMode.SHOW if all commands are operational,
            CommandMode.CONFIG if all commands are configuration.

        Raises:
            ValueError: If the list contains a mix of operational and
                configuration commands.
        """
        operational_flags = [self.is_operational(cmd) for cmd in commands]

        all_operational = all(operational_flags)
        all_config = not any(operational_flags)

        if all_operational:
            return CommandMode.EXEC
        if all_config:
            return CommandMode.CONFIG

        # Mixed commands detected
        raise ValueError("Mixed operational and configuration commands are not allowed.")
