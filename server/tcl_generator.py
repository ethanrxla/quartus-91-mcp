from __future__ import annotations

from pathlib import Path

SUPPORTED_STAGES = {'compile', 'map', 'fit', 'sta'}

# Full compile runs the whole flow. Single stages use execute_module: Quartus II
# 9.1's execute_flow only accepts flow names (-compile, -analysis_and_elaboration,
# ...), so "execute_flow -map/-fit/-sta" fails before anything runs.
_FLOW_TEMPLATE = """\
load_package flow
project_open {{{project_name}}}
execute_flow -compile
project_close
"""

_MODULE_TEMPLATE = """\
load_package flow
project_open {{{project_name}}}
execute_module -tool {stage}
project_close
"""


def generate_compile_script(project_dir: Path, project_name: str) -> Path:
    """Write compile.tcl and return its path."""
    return _write_script(project_dir, project_name, 'compile')


def generate_stage_script(project_dir: Path, project_name: str, stage: str) -> Path:
    """Write <stage>.tcl for map/fit/sta and return its path."""
    if stage not in SUPPORTED_STAGES:
        raise ValueError(f"Unsupported stage: {stage!r}. Must be one of {SUPPORTED_STAGES}")
    return _write_script(project_dir, project_name, stage)


def _write_script(project_dir: Path, project_name: str, stage: str) -> Path:
    script_path = project_dir / f'{stage}.tcl'
    template = _FLOW_TEMPLATE if stage == 'compile' else _MODULE_TEMPLATE
    content = template.format(project_name=project_name, stage=stage)
    script_path.write_text(content, encoding='utf-8')
    return script_path
