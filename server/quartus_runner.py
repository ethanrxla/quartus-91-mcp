from __future__ import annotations

import subprocess
from pathlib import Path

from server.config import load_config
from server import tcl_generator

SUPPORTED_MODES = {'compile', 'map', 'fit', 'sta'}


def resolve_quartus_sh(explicit_path: str | None = None) -> str | None:
    if explicit_path:
        return explicit_path
    config = load_config()
    return config.get("quartusShPath")


def run_quartus_command(
    quartus_sh: str | None,
    project_path: str,
    mode: str,
    top_entity: str | None = None,
) -> dict:
    project = Path(project_path)
    if not project.exists():
        return {"ok": False, "error": "project_path does not exist"}

    quartus_sh = resolve_quartus_sh(quartus_sh)
    if not quartus_sh:
        return {"ok": False, "error": "quartusShPath is not configured"}

    if not Path(quartus_sh).exists():
        return {"ok": False, "error": f"quartus_sh not found at {quartus_sh}"}

    if mode not in SUPPORTED_MODES:
        return {"ok": False, "error": f"unsupported mode: {mode}"}

    # Resolve project name from .qpf stem
    qpf_candidates = sorted(project.glob("*.qpf"))
    project_name = qpf_candidates[0].stem if qpf_candidates else project.name

    # Generate Tcl script
    if mode == 'compile':
        script_path = tcl_generator.generate_compile_script(project, project_name)
    else:
        script_path = tcl_generator.generate_stage_script(project, project_name, mode)

    if not script_path.exists():
        return {"ok": False, "error": f"Tcl script was not created at {script_path}"}

    command = [quartus_sh, "-t", str(script_path)]
    try:
        completed = subprocess.run(
            command,
            cwd=project,
            capture_output=True,
            text=True,
            timeout=600,
        )
        return {
            "ok": completed.returncode == 0,
            "mode": mode,
            "project_name": project_name,
            "command": command,
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc), "mode": mode, "command": command}
