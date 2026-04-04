from __future__ import annotations

from pathlib import Path

from mcp.server.fastmcp import FastMCP

from server.tool_handlers import handle_tool, list_tool_definitions

mcp = FastMCP(
    name="quartus-mcp",
    instructions=(
        "Windows-first Quartus automation bridge. Use these tools to find Quartus, "
        "create/manage projects, add HDL files, run builds, and inspect messages."
    ),
)


@mcp.tool(name="quartus_find_installation", description="Detect Quartus installations and candidate CLI binaries on the local host.")
def quartus_find_installation() -> dict:
    return handle_tool("quartus_find_installation", {})


@mcp.tool(name="quartus_new_project", description="Create a new Quartus project scaffold with starter HDL files.")
def quartus_new_project(project_name: str, root_path: str, top_entity: str, language: str, device: str | None = None) -> dict:
    return handle_tool(
        "quartus_new_project",
        {
            "project_name": project_name,
            "root_path": root_path,
            "top_entity": top_entity,
            "language": language,
            "device": device,
        },
    )


@mcp.tool(name="quartus_list_project_files", description="List Quartus project files under a project root.")
def quartus_list_project_files(project_path: str) -> dict:
    return handle_tool("quartus_list_project_files", {"project_path": project_path})


@mcp.tool(name="quartus_add_source_file", description="Create or add a new HDL source file to the project.")
def quartus_add_source_file(project_path: str, relative_path: str, language: str, template_kind: str | None = None, contents: str | None = None) -> dict:
    return handle_tool(
        "quartus_add_source_file",
        {
            "project_path": project_path,
            "relative_path": relative_path,
            "language": language,
            "template_kind": template_kind,
            "contents": contents,
        },
    )


@mcp.tool(name="quartus_set_top_entity", description="Set or update the TOP_LEVEL_ENTITY assignment in the project .qsf.")
def quartus_set_top_entity(project_path: str, top_entity: str) -> dict:
    return handle_tool("quartus_set_top_entity", {
        "project_path": project_path,
        "top_entity": top_entity,
    })


@mcp.tool(name="quartus_build", description="Run a Quartus build command and return logs plus a summarized result.")
def quartus_build(project_path: str, mode: str, top_entity: str | None = None) -> dict:
    return handle_tool(
        "quartus_build",
        {"project_path": project_path, "mode": mode, "top_entity": top_entity},
    )


@mcp.tool(name="quartus_read_messages", description="Read and summarize latest Quartus errors/warnings from known log outputs.")
def quartus_read_messages(project_path: str, limit: int = 50) -> dict:
    return handle_tool("quartus_read_messages", {"project_path": project_path, "limit": limit})


@mcp.tool(name="quartus_read_timing_summary", description="Read timing summary information from project output files when present.")
def quartus_read_timing_summary(project_path: str) -> dict:
    return handle_tool("quartus_read_timing_summary", {"project_path": project_path})


@mcp.tool(name="quartus_status", description="Return server config, tool inventory, and Quartus availability for quick connection checks.")
def quartus_status() -> dict:
    return {
        "ok": True,
        "server": "quartus-mcp",
        "tools": [tool["name"] for tool in list_tool_definitions()],
        "cwd": str(Path.cwd()),
        "connection": "live",
        "installations": handle_tool("quartus_find_installation", {}).get("installations", []),

    }


if __name__ == "__main__":
    mcp.run()
