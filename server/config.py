from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "quartus_mcp.json"
EXAMPLE_CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "quartus_mcp.example.json"


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_config(config_path: str | None = None) -> dict[str, Any]:
    env_path = os.environ.get("QUARTUS_MCP_CONFIG")
    candidate = Path(config_path or env_path or DEFAULT_CONFIG_PATH)
    if candidate.exists():
        return _load_json(candidate)
    if EXAMPLE_CONFIG_PATH.exists():
        return _load_json(EXAMPLE_CONFIG_PATH)
    return {}
