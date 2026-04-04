# Quartus Project Automation + MCP Spec

## 1. Scope
Build a Windows-first local framework that automates common Quartus project tasks and exposes them through an MCP server.

## 2. File layout
```text
quartus-mcp/
  README.md
  docs/
    architecture.md
    spec.md
    windows-setup.md
    manual-checklist.md
  schema/
    tools.json
  server/
    server.py
    tool_handlers.py
    quartus_locator.py
    quartus_runner.py
    project_scaffold.py
    parsers.py
  scripts/
    find_quartus.ps1
    new_project.ps1
  examples/
    sample_project_config.json
  config/
    quartus_mcp.example.json
```

## 3. Local host assumptions
- Windows 11
- Intel Quartus installed locally
- Quartus CLI tools available under installation directories
- Python 3.11+ preferred
- PowerShell available
- project source lives on Windows filesystem
- MCP client available locally

## 4. Core commands (automation layer)
### Discovery
- find Quartus installation path
- detect available versions/editions
- locate CLI executables such as `quartus_sh`, `quartus_map`, `quartus_fit`, `quartus_sta`

### Project scaffolding
- create new project folder
- create starter HDL file
- create project metadata/config
- create optional pin assignment template

### Project inspection
- list project files
- detect top-level entity
- read project assignments/config
- list constraints files

### Build/compile
- run project compile
- run map/fit/asm/sta subcommands if needed
- capture stdout/stderr
- save build logs

### Parsing
- parse common errors/warnings
- parse timing summary
- parse fitter summary
- summarize missing files or entity mismatches

## 5. MCP tool definitions
### `quartus.find_installation`
Returns detected install paths, versions, editions, and candidate executables.

### `quartus.new_project`
Inputs:
- project_name
- root_path
- top_entity
- device (optional)
- language (`verilog` or `vhdl`)
Creates project scaffold and starter files.

### `quartus.list_project_files`
Inputs:
- project_path
Returns HDL/config/constraint files.

### `quartus.add_source_file`
Inputs:
- project_path
- relative_path
- language
- template_kind
Creates a new HDL source file.

### `quartus.build`
Inputs:
- project_path
- top_entity (optional)
- mode (`compile`, `map`, `fit`, `sta`)
Runs the selected Quartus command and returns exit code, logs, and summarized issues.

### `quartus.read_messages`
Inputs:
- project_path
- limit (optional)
Returns parsed warnings/errors from latest logs.

### `quartus.read_timing_summary`
Inputs:
- project_path
Returns summarized timing data if available.

### `quartus.read_assignments`
Inputs:
- project_path
Returns parsed QSF/constraints summary.

## 6. Out of scope for v1
- board flashing/programming by default
- GUI control of Quartus windows
- block diagram editor automation
- advanced timing closure automation
- schematic capture support
- Docker-first deployment
- cross-platform Linux/macOS parity

## 7. Manual requirements from user
- install Quartus
- confirm which edition/version is installed
- provide project root location preference
- optionally provide target FPGA/device family
- test that Quartus CLI can run from PowerShell or provide installation path

## 8. Intended workflow
1. User installs Quartus locally
2. MCP server detects installation
3. AI client calls `quartus.new_project`
4. User edits/requests HDL changes through AI
5. AI triggers `quartus.build`
6. AI reads/parses failures and proposes fixes
