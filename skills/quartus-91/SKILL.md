---
name: quartus-91
description: Use when building VHDL/Verilog labs in Quartus II 9.1 via quartus-mcp.
version: 1.0.0
author: ethanrxla
license: MIT
metadata:
  hermes:
    tags: [fpga, quartus, altera, vhdl, verilog, mcp, digital-logic]
---

# Quartus II 9.1 with quartus-mcp

Drive **Altera Quartus II 9.1 SP2** (Windows) from an agent: scaffold a project, write HDL,
compile, read the errors, fix, repeat. Built for Digital Logic / CLD coursework (full adders,
muxes, counters, FSMs on DE2-class Cyclone II boards).

Repo: https://github.com/ethanrxla/quartus-91-mcp

## When to Use
- Someone asks you to create, fix or compile a Quartus project, or a VHDL/Verilog lab.
- A Quartus compile failed and they want to know why.
- Not for Quartus Prime / newer Intel releases (untested), simulation (ModelSim), or
  programming the board (that's the Quartus Programmer GUI with the generated `.sof`).

## Setup (once)
1. Quartus II 9.1 SP2 installed; `quartus_sh.exe` usually at
   `C:\altera\91sp2\quartus\bin\quartus_sh.exe` (9.1 uses `bin\`, not `bin64\`).
2. ```powershell
   git clone https://github.com/ethanrxla/quartus-91-mcp quartus-mcp
   cd quartus-mcp
   py -3 -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   copy config\quartus_mcp.example.json config\quartus_mcp.json
   ```
   Edit `config\quartus_mcp.json`: `quartusInstallPath`, `quartusShPath`, `defaultProjectRoot`,
   `defaultLanguage`. The example file points at Quartus Prime Lite 23.1; change it to the 9.1 paths.
   If `quartus_mcp.json` is missing the server silently falls back to the example config.
3. Register the MCP server (stdio): command `<repo>\.venv\Scripts\python.exe`, args `<repo>\app.py`,
   env `QUARTUS_MCP_CONFIG=<repo>\config\quartus_mcp.json`.
   - Hermes: `hermes mcp add quartus --command <python> --env QUARTUS_MCP_CONFIG=<cfg> --args <app.py>`
     (`--args` must come last).
   - Claude Code: `claude mcp add quartus -e QUARTUS_MCP_CONFIG=<cfg> -- <python> <app.py>`.
   - `start_stdio.sh` / `start_http.sh` source `.venv/bin/activate` (POSIX layout); on Windows call
     `.venv\Scripts\python.exe app.py` directly.
4. Check: call `quartus_status` / `quartus_find_installation`; the install must show `"exists": true`.

**No MCP client?** The tools are plain Python. From the repo root:
```python
import sys; sys.path.insert(0, r"<repo>")
from server.tool_handlers import handle_tool
handle_tool("quartus_build", {"project_path": r"C:\path\proj", "mode": "compile"})
```

## Tools
| Tool | What it does |
|---|---|
| `quartus_find_installation` / `quartus_status` | Find `quartus_sh.exe`, show config |
| `quartus_new_project(project_name, root_path, top_entity, language, device?)` | Creates `<root_path>/<project_name>/` with `.qpf`, `.qsf`, starter `src/<top_entity>.vhd\|.v` (a 2-input AND) |
| `quartus_add_source_file(project_path, relative_path, language, contents?)` | Writes the file and adds `VHDL_FILE`/`VERILOG_FILE` to the `.qsf` (idempotent). Without `contents` it writes a stub `new_module` |
| `quartus_set_top_entity(project_path, top_entity)` | Updates `TOP_LEVEL_ENTITY` |
| `quartus_build(project_path, mode)` | Writes `<mode>.tcl`, runs `quartus_sh -t`, returns stdout/stderr/returncode |
| `quartus_read_messages(project_path, limit)` | Parses `.rpt`/`.log` messages |
| `quartus_read_timing_summary` | Looks for `*.sta.rpt` (see pitfalls) |
| `quartus_list_project_files` | Recursive file list (includes `db/`, so it's long after a compile) |

## Procedure
1. **Ask for the board/device** if it matters (pin assignments, programming). DE2 = `EP2C35F672C6`
   (Cyclone II). Pass it as `device`; Quartus fills in `FAMILY` itself on the first compile.
   With no device the project defaults to `FAMILY "Stratix II"`, `DEVICE AUTO`, which compiles
   fine for logic checks but is useless for a real board.
2. `quartus_new_project`. Note `project_path` for every later call is the returned `project_root`
   (`root_path/project_name`), not `root_path`.
3. Write each entity with `quartus_add_source_file` **with `contents`**. One entity per file,
   file name = entity name (Quartus convention; labs often require `Name_YourName.vhd`).
   If the top entity isn't the scaffold's starter, either overwrite `src/<top_entity>.vhd` or
   call `quartus_set_top_entity`; leftover starter files stay registered in the `.qsf`.
4. `quartus_build(mode="compile")`. A small lab compiles in ~10 s (map, fit, assembler, classic
   timing). `ok` = `returncode == 0`.
5. On failure, read the errors from `stdout`, lines starting `Error (` e.g.
   `Error (10482): VHDL error at andgate.vhd(4): object "c" is used but not declared File: ... Line: 4`.
   The file and line are inside the text (`<file>(<line>)`); fix that line and rebuild.
   Ignore the trailing summary `Error:` lines ("Full Compilation was unsuccessful ...").
6. On success, report: errors/warnings count from `Full Compilation was successful. 0 errors, N warnings`,
   the worst-case delay from `<project>.tan.summary`, and the outputs (`<project>.sof` for the
   Programmer, `.pof`, `.pin`).
7. Pins (for a real board): Quartus warns `Critical Warning: No exact pin location assignment(s)`.
   No tool sets pins; append `set_location_assignment PIN_XX -to <port>` lines to the `.qsf`
   using the board's pin table from its user manual (never guessed pins), then recompile.

## Pitfalls (verified against 9.1 SP2 Web Edition)
- **Only `mode="compile"` works.** `map`, `fit` and `sta` generate `execute_flow -map|-fit|-sta`,
  which 9.1's `flow` package rejects: the shell exits 3 with only
  `Error: Evaluation of Tcl script ...map.tcl unsuccessful`. Use `compile` for everything.
- **`quartus_read_messages` misses most 9.1 messages.** Its regex needs `Severity (code):`.
  9.1 writes coded messages only for HDL errors (`Error (10482): ...`); warnings and critical warnings
  are uncoded (`Warning: ...`, `Critical Warning: ...`) and are dropped, so a build with 5 warnings
  returns `messages: []`. Also its `File "x", Line n` pattern doesn't match 9.1's trailing
  `File: x Line: n`, so `source_file`/`line_number` are never set. Read `quartus_build`'s stdout or
  grep the reports: `grep -hE '^(Error|Critical Warning|Warning)' *.rpt`.
- **`quartus_read_timing_summary` returns nothing on 9.1.** 9.1 runs the Classic Timing Analyzer
  (`quartus_tan`), which writes `<project>.tan.rpt` / `.tan.summary`, not `*.sta.rpt`. Read
  `.tan.summary` (`Worst-case tpd`, `Actual Time`, `Failed Paths`).
- `quartus_new_project` overwrites the `.qpf` every time but only adds to an existing `.qsf`;
  re-running it on the same name is safe but won't reset assignments.
- Builds have a 600 s timeout in `quartus_runner.py`. Fine for labs.
- Common harmless warnings on Web Edition: LogicLock needs a subscription license; missing output
  pin load capacitance; "Reserve All Unused Pins" default.
- The `.gitignore` ignores `*.rpt` and `*.log`; don't commit `db/`, `incremental_db/` either.

## Verify before reporting
Compile result line + the `.sof` exists. If you changed HDL, recompile after the last edit;
don't report a fix that wasn't compiled.
