from __future__ import annotations

import re
from pathlib import Path


def upsert_assignment(qsf_path: Path, name: str, value: str) -> None:
    """Update an existing set_global_assignment line in-place, or append if not present.

    Preserves all other lines unchanged. Raises FileNotFoundError if qsf_path
    does not exist.
    """
    if not qsf_path.exists():
        raise FileNotFoundError(f"QSF not found: {qsf_path}")

    pattern = re.compile(
        r'^set_global_assignment\s+-name\s+' + re.escape(name) + r'\s+.*$',
        re.IGNORECASE,
    )
    lines = qsf_path.read_text(encoding='utf-8').splitlines(keepends=True)
    new_line = f'set_global_assignment -name {name} {value}\n'

    found = False
    for i, line in enumerate(lines):
        if pattern.match(line.rstrip('\n').rstrip('\r')):
            lines[i] = new_line
            found = True
            break

    if not found:
        # Ensure file ends with newline before appending
        if lines and not lines[-1].endswith('\n'):
            lines[-1] += '\n'
        lines.append(new_line)

    qsf_path.write_text(''.join(lines), encoding='utf-8')


def append_file_assignment(qsf_path: Path, file_type: str, relative_path: str) -> None:
    """Append a VHDL_FILE or VERILOG_FILE assignment idempotently.

    Does nothing if the exact line already exists. Raises FileNotFoundError
    if qsf_path does not exist.
    """
    if not qsf_path.exists():
        raise FileNotFoundError(f"QSF not found: {qsf_path}")

    target_line = f'set_global_assignment -name {file_type} {relative_path}'
    text = qsf_path.read_text(encoding='utf-8')

    # Idempotency check — exact line already present
    for line in text.splitlines():
        if line.strip() == target_line:
            return

    # Append
    if text and not text.endswith('\n'):
        text += '\n'
    text += target_line + '\n'
    qsf_path.write_text(text, encoding='utf-8')
