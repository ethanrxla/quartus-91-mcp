# Quartus MCP Architecture

## Overview
Quartus MCP is a local, Windows-oriented bridge between AI tools and Intel Quartus.

### Layers
1. **Quartus installation**
   - native Windows install
   - provides Quartus CLI binaries and project toolchain

2. **Automation layer**
   - Python scripts that discover Quartus, manage project folders, invoke build commands, and parse logs

3. **MCP server layer**
   - exposes safe, structured tools to AI clients
   - returns JSON results, not raw shell chaos

4. **AI client**
   - Claude Code / Codex / other MCP-capable tools
   - uses tool calls to inspect and operate on Quartus projects

## Data flow
AI client -> MCP tool call -> local Python handler -> Quartus CLI / file parser -> structured JSON response

## Host assumptions
- Windows 11 host
- Quartus installed locally
- Python available locally
- project files stored on Windows filesystem
- AI client can run or connect to a local MCP server

## v1 strategy
Start with file/project/build/log operations only.
Keep hardware programming and advanced board integration out of the critical path.

## Safety model
- no arbitrary shell passthrough as a first-class tool
- only named operations with validated parameters
- workspace-root restricted project operations when possible
- explicit config for Quartus path detection

## Future extensions
- board profiles
- pin planner helpers
- timing-report parsers
- testbench generation
- programmer integration
- schematic/block-diagram helpers if practical
