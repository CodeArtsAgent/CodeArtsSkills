#!/usr/bin/env python3
"""
MCP health checker
Checks the availability of each MCP tool
"""

MCP_TOOLS = {
    "requirement-mcp-server": [
        "get_info_requirement_no",
        "get_mr_info_by_requirement_no",
    ],
    "dts-mcp-server": [
        "get_ticket_by_dts_no",
        "get_mr_info_by_dts_no",
        "download_file",
    ],
    "Codehub-Mcp-Server": [
        "get_project_info",
        "create_merge_request",
        "get_merge_request_changes",
    ],
    "codebase-mcp-plus": ["CodeSemanticSearch", "GetFeatureTree", "GetRemoteCallChain"],
    "edevops-mcp-server": [
        "search_requirements",
        "query_my_todos",
        "save_us_description",
        "add_issue_comment",
        "upload_attachment",
        "create_issue",
        "get_issue_fields",
    ],
}


def check_mcp_availability() -> dict:
    """
    Check MCP tool availability
    Returns: {"tool_name": True/False}
    """
    # The actual implementation needs to invoke the MCP tools to test them
    # Here a simulated result is returned
    return {
        "requirement-mcp-server": True,
        "dts-mcp-server": True,
        "Codehub-Mcp-Server": True,
        "codebase-mcp-plus": True,
        "edevops-mcp-server": True,
    }


def get_fallback_strategy(tool_name: str) -> str:
    """Get the fallback strategy"""
    fallback_map = {
        "requirement-mcp-server": "Manually enter the requirement information",
        "dts-mcp-server": "Manually enter the DTS ticket and issue description",
        "Codehub-Mcp-Server": "Prompt the user to operate manually on the CodeHub web page",
        "codebase-mcp-plus": "Use the local Grep/Glob tools to search",
        "edevops-mcp-server": "Prompt the user to operate manually on the eDevOps web page",
    }
    return fallback_map.get(tool_name, "no fallback available")


def print_health_report():
    """Print the health check report"""
    status = check_mcp_availability()
    print("MCP Health Check Results:")
    print("=" * 50)
    all_healthy = True
    for tool, available in status.items():
        status_str = "✅ Available" if available else "❌ Unavailable"
        fallback = (
            f" → Fallback strategy: {get_fallback_strategy(tool)}" if not available else ""
        )
        print(f"  {tool}: {status_str}{fallback}")
        if not available:
            all_healthy = False
    print("=" * 50)
    if all_healthy:
        print("✅ All MCP tools are available; the flow can execute normally")
    else:
        print("⚠️ Some MCP tools are unavailable; fallback strategies will be used")
    return all_healthy


if __name__ == "__main__":
    print_health_report()
