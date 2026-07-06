"""Unit tests for the command classifier."""

import pytest

from mcp_server.models import CommandMode
from mcp_server.validation.classifier import CommandClassifier


@pytest.fixture
def classifier() -> CommandClassifier:
    return CommandClassifier()


class TestIsOperational:
    """Tests for single command classification."""

    def test_show_commands(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("show version") is True
        assert classifier.is_operational("show ip interface brief") is True
        assert classifier.is_operational("show running-config") is True
        assert classifier.is_operational("show ip route") is True

    def test_ping_traceroute(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("ping 1.1.1.1") is True
        assert classifier.is_operational("traceroute 8.8.8.8") is True

    def test_dir_more(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("dir flash:") is True
        assert classifier.is_operational("more system:running-config") is True

    def test_config_commands(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("interface Loopback0") is False
        assert classifier.is_operational("ip address 10.0.0.1 255.255.255.0") is False
        assert classifier.is_operational("hostname R1") is False
        assert classifier.is_operational("router ospf 1") is False

    def test_case_insensitive(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("Show Version") is True
        assert classifier.is_operational("SHOW IP ROUTE") is True
        assert classifier.is_operational("PING 1.1.1.1") is True

    def test_whitespace_handling(self, classifier: CommandClassifier) -> None:
        assert classifier.is_operational("  show version  ") is True
        assert classifier.is_operational("  interface Gi0/0  ") is False


class TestClassifyCommands:
    """Tests for batch command classification."""

    def test_all_exec(self, classifier: CommandClassifier) -> None:
        commands = ["show version", "show ip route", "ping 1.1.1.1"]
        assert classifier.classify_commands(commands) == CommandMode.EXEC

    def test_all_config(self, classifier: CommandClassifier) -> None:
        commands = ["interface Loopback0", "ip address 10.0.0.1 255.255.255.0", "no shutdown"]
        assert classifier.classify_commands(commands) == CommandMode.CONFIG

    def test_mixed_raises(self, classifier: CommandClassifier) -> None:
        commands = ["show version", "interface Loopback100"]
        with pytest.raises(ValueError, match="Mixed operational and configuration"):
            classifier.classify_commands(commands)

    def test_single_exec(self, classifier: CommandClassifier) -> None:
        assert classifier.classify_commands(["show version"]) == CommandMode.EXEC

    def test_single_config(self, classifier: CommandClassifier) -> None:
        assert classifier.classify_commands(["hostname R1"]) == CommandMode.CONFIG


class TestCustomPrefixes:
    """Tests for custom operational prefixes."""

    def test_custom_prefixes(self) -> None:
        custom = CommandClassifier(operational_prefixes=("show", "display"))
        assert custom.is_operational("display version") is True
        assert custom.is_operational("ping 1.1.1.1") is False
