#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
. .venv/bin/activate
export QUARTUS_MCP_CONFIG="${QUARTUS_MCP_CONFIG:-$(pwd)/config/quartus_mcp.json}"
exec python - <<'PY'
from server.server import mcp
mcp.run('streamable-http')
PY
