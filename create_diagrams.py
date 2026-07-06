"""Generate architecture diagrams for the Cisco MCP Server PPT - Agent Centric."""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import os

OUTPUT_DIR = "diagrams"


def create_main_architecture():
    """Create the main agent-centric architecture diagram."""
    fig, ax = plt.subplots(1, 1, figsize=(16, 11))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(8, 10.7, "Agent-Centric Architecture — Cisco MCP Server",
            fontsize=18, fontweight="bold", ha="center", va="center", color="#1a1a2e")

    # --- Multiple Agents Layer ---
    agent_data = [
        (2.5, "Incident\nResponse Agent", "#4361ee"),
        (5.5, "Network\nDiagnostics Agent", "#7b2cbf"),
        (8.5, "Remediation\nAgent", "#ef476f"),
        (11.5, "Compliance\nAudit Agent", "#ff6b35"),
        (14, "Custom\nAgent", "#666"),
    ]
    for x, label, color in agent_data:
        box = FancyBboxPatch((x - 1.1, 9.3), 2.2, 1.1, boxstyle="round,pad=0.08",
                             facecolor=color, edgecolor=color, linewidth=1.5, alpha=0.9)
        ax.add_patch(box)
        ax.text(x, 9.85, label, fontsize=8.5, fontweight="bold",
                ha="center", va="center", color="white")

    ax.text(8, 9.0, "Multiple AI Agents (concurrent access)", fontsize=9,
            ha="center", color="#666", fontstyle="italic")

    # Arrows from agents to Gateway
    for x, _, _ in agent_data:
        ax.annotate("", xy=(8, 8.1), xytext=(x, 9.3),
                    arrowprops=dict(arrowstyle="-|>", color="#999", lw=1, connectionstyle="arc3,rad=0"))

    # --- BigFix AEX Gateway ---
    gw_box = FancyBboxPatch((3, 7.0), 10, 1.1, boxstyle="round,pad=0.12",
                            facecolor="#1a1a2e", edgecolor="#0d0d1a", linewidth=2.5)
    ax.add_patch(gw_box)
    ax.text(8, 7.7, "BigFix AEX Gateway", fontsize=14, fontweight="bold",
            ha="center", va="center", color="white")
    ax.text(8, 7.25, "No-Code / Low-Code Agentic AI Platform  |  Tool Discovery  |  Agent Orchestration",
            fontsize=9, ha="center", va="center", color="#a0a0c0")

    # Arrow Gateway to MCP
    ax.annotate("", xy=(8, 6.0), xytext=(8, 7.0),
                arrowprops=dict(arrowstyle="-|>", color="#06d6a0", lw=2.5))
    ax.text(9.8, 6.5, "MCP Protocol (SSE)\nTool Discovery + Invocation",
            fontsize=9, ha="center", color="#06d6a0", fontweight="bold")

    # --- MCP Server ---
    server_box = FancyBboxPatch((2, 2.0), 12, 4.0, boxstyle="round,pad=0.15",
                                facecolor="#f0faf5", edgecolor="#06d6a0", linewidth=2.5)
    ax.add_patch(server_box)
    ax.text(8, 5.7, "Cisco MCP Server (FastMCP + SSE Transport)",
            fontsize=13, fontweight="bold", ha="center", va="center", color="#1a1a2e")

    # Exposed Tools
    ax.text(8, 5.25, "Exposed Tools (auto-discovered by Gateway)", fontsize=9,
            ha="center", color="#555", fontstyle="italic")

    tool1_box = FancyBboxPatch((2.8, 4.3), 4.5, 0.8, boxstyle="round,pad=0.08",
                               facecolor="#06d6a0", edgecolor="#05a67a", linewidth=1.5)
    ax.add_patch(tool1_box)
    ax.text(5.05, 4.8, "execute_exec_command", fontsize=10, fontweight="bold",
            ha="center", va="center", color="#1a1a2e", family="monospace")
    ax.text(5.05, 4.48, "show, ping, traceroute, clear", fontsize=8,
            ha="center", va="center", color="#1a4a3a")

    tool2_box = FancyBboxPatch((8.7, 4.3), 4.5, 0.8, boxstyle="round,pad=0.08",
                               facecolor="#06d6a0", edgecolor="#05a67a", linewidth=1.5)
    ax.add_patch(tool2_box)
    ax.text(10.95, 4.8, "execute_config_command", fontsize=10, fontweight="bold",
            ha="center", va="center", color="#1a1a2e", family="monospace")
    ax.text(10.95, 4.48, "interface, router, hostname, ACL", fontsize=8,
            ha="center", va="center", color="#1a4a3a")

    # Validation + Connector
    val_box = FancyBboxPatch((3, 3.2), 4.5, 0.8, boxstyle="round,pad=0.08",
                             facecolor="#ffd166", edgecolor="#e6a800", linewidth=1.5)
    ax.add_patch(val_box)
    ax.text(5.25, 3.7, "Validation Layer", fontsize=10, fontweight="bold",
            ha="center", va="center", color="#1a1a2e")
    ax.text(5.25, 3.38, "Dangerous cmd blocking | Sanitization", fontsize=8,
            ha="center", va="center", color="#555")

    conn_box = FancyBboxPatch((8.5, 3.2), 4.5, 0.8, boxstyle="round,pad=0.08",
                              facecolor="#118ab2", edgecolor="#0a6b8a", linewidth=1.5)
    ax.add_patch(conn_box)
    ax.text(10.75, 3.7, "SSH Connector", fontsize=10, fontweight="bold",
            ha="center", va="center", color="white")
    ax.text(10.75, 3.38, "Scrapli + Paramiko | Legacy SSH support", fontsize=8,
            ha="center", va="center", color="#d0e8f0")

    # Audit
    audit_box = FancyBboxPatch((5, 2.2), 6, 0.6, boxstyle="round,pad=0.06",
                               facecolor="#ef476f", edgecolor="#c92a4f", linewidth=1.5)
    ax.add_patch(audit_box)
    ax.text(8, 2.55, "Audit Logging — JSON structured, every operation traced",
            fontsize=9, fontweight="bold", ha="center", va="center", color="white")

    # Arrow to devices
    ax.annotate("", xy=(8, 1.2), xytext=(8, 2.0),
                arrowprops=dict(arrowstyle="-|>", color="#118ab2", lw=2.5))
    ax.text(9.5, 1.6, "SSH (Port 22)", fontsize=9, ha="center",
            color="#118ab2", fontstyle="italic")

    # Cisco Devices
    dev_box = FancyBboxPatch((4, 0.3), 8, 0.8, boxstyle="round,pad=0.1",
                             facecolor="#073b4c", edgecolor="#052a36", linewidth=2)
    ax.add_patch(dev_box)
    ax.text(8, 0.8, "Cisco Network Devices (IOS / IOS-XE)", fontsize=12,
            fontweight="bold", ha="center", va="center", color="white")
    ax.text(8, 0.45, "Routers  |  Switches  |  Firewalls", fontsize=9,
            ha="center", va="center", color="#a0d0e0")

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/01_architecture.png", dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close()
    print("  ✓ 01_architecture.png")


def create_gateway_flow():
    """Create the Gateway integration flow diagram."""
    fig, ax = plt.subplots(1, 1, figsize=(14, 8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(7, 7.7, "How Agents Use MCP Tools via BigFix AEX Gateway",
            fontsize=16, fontweight="bold", ha="center", va="center", color="#1a1a2e")

    # Step boxes
    steps = [
        (7, 6.8, "1", "MCP Server starts on Linux, exposes tools via SSE endpoint",
         "#118ab2", "http://10.1.150.3:8000/sse"),
        (7, 5.8, "2", "BigFix AEX Gateway connects to MCP Server, discovers available tools",
         "#1a1a2e", "Auto-discovers: execute_exec_command, execute_config_command"),
        (7, 4.8, "3", "Tools become available to ALL agents configured in the Gateway",
         "#7b2cbf", "Any agent on the platform can now invoke network operations"),
        (7, 3.8, "4", "Agent decides to use a tool based on user query / task",
         "#4361ee", "User: \"check interfaces on 10.1.15.113\" → Agent selects exec tool"),
        (7, 2.8, "5", "Gateway sends tool call to MCP Server via SSE protocol",
         "#06d6a0", "POST /messages/ → {tool: execute_exec_command, args: {...}}"),
        (7, 1.8, "6", "MCP Server validates, executes on device, returns result",
         "#ef476f", "SSH → Cisco device → structured JSON response → Agent"),
    ]

    for x, y, num, title, color, detail in steps:
        # Number circle
        circle = plt.Circle((1.5, y), 0.3, facecolor=color, edgecolor=color)
        ax.add_patch(circle)
        ax.text(1.5, y, num, fontsize=12, fontweight="bold",
                ha="center", va="center", color="white")
        # Content
        ax.text(2.3, y + 0.1, title, fontsize=10, fontweight="bold",
                ha="left", va="center", color="#1a1a2e")
        ax.text(2.3, y - 0.2, detail, fontsize=8.5, ha="left", va="center",
                color="#555", family="monospace")

    # Key insight box
    insight_box = FancyBboxPatch((2, 0.3), 10, 0.8, boxstyle="round,pad=0.1",
                                 facecolor="#f0f0ff", edgecolor="#4361ee", linewidth=2)
    ax.add_patch(insight_box)
    ax.text(7, 0.7, "KEY: MCP Server = Tool Provider  |  Gateway = Tool Router  |  Agents = Tool Consumers",
            fontsize=10, fontweight="bold", ha="center", va="center", color="#4361ee")

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/02_gateway_flow.png", dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close()
    print("  ✓ 02_gateway_flow.png")


def create_multi_agent_diagram():
    """Show how multiple agents share the same MCP tools."""
    fig, ax = plt.subplots(1, 1, figsize=(14, 8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(7, 7.7, "Multi-Agent Architecture — Shared MCP Tools",
            fontsize=16, fontweight="bold", ha="center", va="center", color="#1a1a2e")

    # Agents
    agents = [
        (2, 6.5, "Incident\nResponse\nAgent", "#4361ee",
         "• Diagnoses network issues\n• Runs show commands\n• Correlates with alerts"),
        (5.5, 6.5, "Change\nManagement\nAgent", "#7b2cbf",
         "• Applies config changes\n• Pre/post validation\n• Rollback on failure"),
        (9, 6.5, "Compliance\nAgent", "#ef476f",
         "• Audits running config\n• Checks security policies\n• Reports violations"),
        (12.5, 6.5, "Monitoring\nAgent", "#ff6b35",
         "• Periodic health checks\n• Interface status\n• BGP/OSPF neighbor state"),
    ]

    for x, y, name, color, desc in agents:
        box = FancyBboxPatch((x - 1.2, y - 0.8), 2.4, 1.6, boxstyle="round,pad=0.08",
                             facecolor=color, edgecolor=color, linewidth=1.5, alpha=0.9)
        ax.add_patch(box)
        ax.text(x, y + 0.3, name, fontsize=9, fontweight="bold",
                ha="center", va="center", color="white")
        # Description below
        ax.text(x, y - 1.3, desc, fontsize=7, ha="center", va="top", color="#444")

    # Gateway bar
    gw_box = FancyBboxPatch((1.5, 3.2), 11, 0.8, boxstyle="round,pad=0.1",
                            facecolor="#1a1a2e", edgecolor="#0d0d1a", linewidth=2)
    ax.add_patch(gw_box)
    ax.text(7, 3.6, "BigFix AEX Gateway — Routes tool calls from any agent to MCP Server",
            fontsize=10, fontweight="bold", ha="center", va="center", color="white")

    # Arrows from agents to gateway
    for x, _, _, _, _ in agents:
        ax.annotate("", xy=(x, 4.0), xytext=(x, 4.9),
                    arrowprops=dict(arrowstyle="-|>", color="#999", lw=1.5))

    # Arrow to MCP
    ax.annotate("", xy=(7, 2.2), xytext=(7, 3.2),
                arrowprops=dict(arrowstyle="-|>", color="#06d6a0", lw=2.5))

    # MCP Tools
    mcp_box = FancyBboxPatch((3, 1.2), 8, 1.0, boxstyle="round,pad=0.1",
                             facecolor="#06d6a0", edgecolor="#05a67a", linewidth=2)
    ax.add_patch(mcp_box)
    ax.text(7, 1.85, "Cisco MCP Server — Shared Tool Provider",
            fontsize=11, fontweight="bold", ha="center", va="center", color="#1a1a2e")
    ax.text(7, 1.4, "execute_exec_command    |    execute_config_command",
            fontsize=9, ha="center", va="center", color="#1a4a3a", family="monospace")

    # Arrow to devices
    ax.annotate("", xy=(7, 0.6), xytext=(7, 1.2),
                arrowprops=dict(arrowstyle="-|>", color="#118ab2", lw=2))

    # Devices
    ax.text(7, 0.3, "Cisco Routers & Switches (SSH)", fontsize=10,
            ha="center", va="center", color="#073b4c", fontweight="bold")

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/03_multi_agent.png", dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close()
    print("  ✓ 03_multi_agent.png")


def create_deployment_diagram():
    """Create deployment diagram."""
    fig, ax = plt.subplots(1, 1, figsize=(14, 7))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(7, 6.7, "Deployment Architecture", fontsize=16, fontweight="bold",
            ha="center", va="center", color="#1a1a2e")

    # BigFix AEX Platform
    box1 = FancyBboxPatch((0.3, 2.5), 3.5, 3.5, boxstyle="round,pad=0.15",
                          facecolor="#1a1a2e", edgecolor="#0d0d1a", linewidth=2)
    ax.add_patch(box1)
    ax.text(2.05, 5.6, "BigFix AEX", fontsize=12, fontweight="bold",
            ha="center", va="center", color="white")
    ax.text(2.05, 5.1, "Gateway Platform", fontsize=10, ha="center", color="#a0a0c0")
    ax.text(2.05, 4.4, "• Agent Orchestration", fontsize=8.5, ha="center", color="#c0c0e0")
    ax.text(2.05, 4.0, "• Tool Discovery", fontsize=8.5, ha="center", color="#c0c0e0")
    ax.text(2.05, 3.6, "• No-Code Agent Builder", fontsize=8.5, ha="center", color="#c0c0e0")
    ax.text(2.05, 3.2, "• Multi-Agent Support", fontsize=8.5, ha="center", color="#c0c0e0")
    ax.text(2.05, 2.8, "• LLM Integration", fontsize=8.5, ha="center", color="#c0c0e0")

    # Arrow
    ax.annotate("", xy=(5, 4.25), xytext=(3.8, 4.25),
                arrowprops=dict(arrowstyle="-|>", color="#06d6a0", lw=2.5))
    ax.text(4.4, 4.7, "SSE", fontsize=9, ha="center", color="#06d6a0", fontweight="bold")
    ax.text(4.4, 3.9, ":8000", fontsize=8, ha="center", color="#666")

    # MCP Server
    box2 = FancyBboxPatch((5, 2.5), 4, 3.5, boxstyle="round,pad=0.15",
                          facecolor="#06d6a0", edgecolor="#05a67a", linewidth=2)
    ax.add_patch(box2)
    ax.text(7, 5.6, "Linux Server", fontsize=12, fontweight="bold",
            ha="center", va="center", color="#1a1a2e")
    ax.text(7, 5.1, "10.1.150.3", fontsize=9, ha="center", color="#1a4a3a",
            family="monospace")
    ax.text(7, 4.4, "Cisco MCP Server", fontsize=10, ha="center", color="#1a1a2e",
            fontweight="bold")
    ax.text(7, 3.9, "FastMCP + SSE", fontsize=9, ha="center", color="#1a4a3a")
    ax.text(7, 3.4, "systemd managed", fontsize=9, ha="center", color="#1a4a3a")
    ax.text(7, 2.9, "Auto-restart", fontsize=9, ha="center", color="#1a4a3a")

    # Arrow
    ax.annotate("", xy=(10.2, 4.25), xytext=(9, 4.25),
                arrowprops=dict(arrowstyle="-|>", color="#118ab2", lw=2.5))
    ax.text(9.6, 4.7, "SSH", fontsize=9, ha="center", color="#118ab2", fontweight="bold")
    ax.text(9.6, 3.9, ":22", fontsize=8, ha="center", color="#666")

    # Cisco Devices
    box3 = FancyBboxPatch((10.2, 2.5), 3.5, 3.5, boxstyle="round,pad=0.15",
                          facecolor="#073b4c", edgecolor="#052a36", linewidth=2)
    ax.add_patch(box3)
    ax.text(11.95, 5.6, "Cisco Devices", fontsize=12, fontweight="bold",
            ha="center", va="center", color="white")
    ax.text(11.95, 4.8, "● R1 (10.1.15.113)", fontsize=9, ha="center",
            color="#a0d0e0", family="monospace")
    ax.text(11.95, 4.3, "● R2 (10.10.10.2)", fontsize=9, ha="center",
            color="#a0d0e0", family="monospace")
    ax.text(11.95, 3.8, "● SW1 (10.10.10.3)", fontsize=9, ha="center",
            color="#a0d0e0", family="monospace")
    ax.text(11.95, 3.1, "IOS / IOS-XE", fontsize=10, ha="center", color="#70b0c0")

    # Bottom flow summary
    ax.text(7, 1.5, "Agent → Gateway → MCP Server → SSH → Cisco Device → Response → Agent",
            fontsize=11, ha="center", va="center", color="#333", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#f8f8ff", edgecolor="#4361ee", linewidth=1.5))

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/04_deployment.png", dpi=200, bbox_inches="tight",
                facecolor="white")
    plt.close()
    print("  ✓ 04_deployment.png")


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Generating PPT diagrams...\n")
    create_main_architecture()
    create_gateway_flow()
    create_multi_agent_diagram()
    create_deployment_diagram()
    print(f"\n✓ All diagrams saved to '{OUTPUT_DIR}/' folder.")
    print("  Insert these PNGs into your PowerPoint slides.")
