from __future__ import annotations

from pathlib import Path

from server.config import load_config
from server.quartus_locator import find_quartus_installations
from server.project_scaffold import create_project_scaffold
from server.parsers import read_recent_messages, read_timing_summary
from server.quartus_runner import run_quartus_command
from server import qsf_writer


def list_tool_definitions() -> list[dict]:
    return [
        {"name": "quartus_find_installation"},
        {"name": "quartus_new_project"},
        {"name": "quartus_list_project_files"},
        {"name": "quartus_add_source_file"},
        {"name": "quartus_set_top_entity"},
        {"name": "quartus_build"},
        {"name": "quartus_read_messages"},
        {"name": "quartus_read_timing_summary"},
        {"name": "quartus_status"},
    ]


def handle_tool(name: str, arguments: dict) -> dict:
    if name == "quartus_find_installation":
        config = load_config()
        return {
            "ok": True,
            "installations": find_quartus_installations(config.get("quartusInstallPath")),
            "configuredQuartusShPath": config.get("quartusShPath"),
        }

    if name == "quartus_new_project":
        return create_project_scaffold(
            project_name=arguments["project_name"],
            root_path=arguments["root_path"],
            top_entity=arguments["top_entity"],
            language=arguments["language"],
            device=arguments.get("device"),
        )

    if name == "quartus_list_project_files":
        root = Path(arguments["project_path"])
        files = [str(path) for path in root.rglob("*") if path.is_file()]
        return {"ok": True, "files": files}

    if name == "quartus_add_source_file":
        root = Path(arguments["project_path"])
        if not root.exists():
            return {"ok": False, "error": "project_path does not exist"}

        # QSF must exist — locate it first
        qsf_candidates = list(root.glob("*.qsf"))
        if not qsf_candidates:
            return {"ok": False, "error": "No .qsf file found; run quartus_new_project first"}
        qsf_path = qsf_candidates[0]

        relative_path = arguments["relative_path"]
        language = arguments["language"]
        target = root / relative_path

        # File-write operation
        target.parent.mkdir(parents=True, exist_ok=True)
        contents = arguments.get("contents")
        if contents is not None:
            target.write_text(contents, encoding="utf-8")
        elif language == "verilog":
            target.write_text("module new_module();\nendmodule\n", encoding="utf-8")
        else:
            target.write_text(
                "library ieee;\nuse ieee.std_logic_1164.all;\n"
                "entity new_module is end entity;\n"
                "architecture rtl of new_module is begin end architecture;\n",
                encoding="utf-8",
            )

        # QSF-registration operation (idempotent)
        file_type = "VHDL_FILE" if language == "vhdl" else "VERILOG_FILE"
        qsf_writer.append_file_assignment(qsf_path, file_type, relative_path)

        return {"ok": True, "file": str(target), "qsf": str(qsf_path)}

    if name == "quartus_set_top_entity":
        project_path = arguments.get("project_path", "")
        top_entity = arguments.get("top_entity", "")

        if not top_entity:
            return {"ok": False, "error": "top_entity must not be empty"}

        root = Path(project_path)
        if not root.exists():
            return {"ok": False, "error": "project_path does not exist"}

        qsf_candidates = list(root.glob("*.qsf"))
        if not qsf_candidates:
            return {"ok": False, "error": "No .qsf file found in project_path"}

        qsf_path = qsf_candidates[0]
        qsf_writer.upsert_assignment(qsf_path, "TOP_LEVEL_ENTITY", top_entity)
        return {"ok": True, "qsf": str(qsf_path), "top_entity": top_entity}

    if name == "quartus_read_messages":
        return read_recent_messages(arguments["project_path"], arguments.get("limit", 50))

    if name == "quartus_read_timing_summary":
        return read_timing_summary(arguments["project_path"])

    if name == "quartus_build":
        config = load_config()
        return run_quartus_command(
            quartus_sh=config.get("quartusShPath"),
            project_path=arguments["project_path"],
            mode=arguments["mode"],
            top_entity=arguments.get("top_entity"),
        )

    if name == "quartus_status":
        config = load_config()
        return {
            "ok": True,
            "config": config,
            "tools": [tool["name"] for tool in list_tool_definitions()],
            "installations": find_quartus_installations(config.get("quartusInstallPath")),
        }

    return {"ok": False, "error": f"Unknown tool: {name}"}
